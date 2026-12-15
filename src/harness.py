"""
Harness — единый интерфейс к LLM.

Идея простая: все реальные бэкенды (OpenAI, GigaChat, Anthropic, локальный
vLLM) реализуют один и тот же класс `LLMClient`. Evaluator ничего не знает
о том, что стоит внутри — он просто вызывает `.complete(prompt)`.

Реальные клиенты: `GigaChatClient` и `OpenAIClient` (OpenAI и любые
OpenAI-совместимые локальные серверы). Заглушки `EchoModel` и `NoisyModel`
нужны, чтобы стенд крутился end-to-end без ключей API; они умеют отвечать
на T1, T2 и T3.
"""

from __future__ import annotations

import random
import re
import textwrap
import time
from abc import ABC, abstractmethod

from .schema import Prediction


SYSTEM = "Analyze the supplied code. Follow the requested output format exactly."


class LLMClient(ABC):
    """Абстрактный клиент к языковой модели."""

    name: str

    # Baseline-заглушки читают эталон из блока ORACLE в промпте. Флаг по
    # умолчанию False — любой новый реальный клиент получает чистый промпт,
    # даже если про этот флаг не знает.
    needs_oracle: bool = False

    @abstractmethod
    def complete(self, prompt: str) -> str:
        """Возвращает сырой текстовый ответ модели."""

    def predict(self, case_id: str, prompt: str) -> Prediction:
        """Обёртка с измерением времени и обработкой исключений."""
        self.usage = {}
        started = time.perf_counter()
        try:
            raw = self.complete(prompt)
            err: str | None = None
        except Exception as exc:  # noqa: BLE001 — ловим всё, чтобы прогон не падал
            raw = ""
            err = f"{type(exc).__name__}: {exc}"
        latency_ms = (time.perf_counter() - started) * 1000
        return Prediction(
            case_id=case_id,
            model_name=self.name,
            raw_output=raw,
            latency_ms=latency_ms,
            tokens_in=self.usage.get("prompt_tokens") or 0,
            tokens_out=self.usage.get("completion_tokens") or 0,
            error=err,
        )


# [ \t]* а не \s*: иначе при пустом `FIX:` регулярка «перепрыгивала» на
# следующую строку и читала вместо фикса ``` или слово python.
_FIX_LINE_RE = re.compile(r"^FIX:[ \t]*(.*)$", re.MULTILINE)
_KEY_LINE_RE = re.compile(r"^[A-Z][A-Z_]*:")
_CODE_BLOCK_RE = re.compile(r"```[ \t]*\w*[ \t]*\n(.*?)```", re.DOTALL)
_DELETE_RE = re.compile(
    r"\(?\s*(delete|remove)( (the|this))?( line)?\s*\)?\.?", re.IGNORECASE
)
_TYPE_LINE_RE = re.compile(r"^TYPE:\s*(\S+)", re.MULTILINE)
# Oracle-блок T2 (см. tasks/task2_security.build_prompt).
_T2_ORACLE_RE = re.compile(r"ORACLE_LINES=([\d,]+)\s+ORACLE_CWE=(\S+)")
# Oracle-блок T3 (см. tasks/task3_refactor.build_prompt) и исходный код кейса.
_T3_ORACLE_RE = re.compile(r"ORACLE_T3_BEGIN\n(.*?)\nORACLE_T3_END", re.DOTALL)
_T3_SOURCE_RE = re.compile(r"Code:\n```python\n(.*?)\n```", re.DOTALL)


class EchoModel(LLMClient):
    """Отвечает эталоном, зашитым прямо в промпт. Верхняя граница точности."""

    name = "echo-oracle"
    needs_oracle = True

    def complete(self, prompt: str) -> str:
        t3 = _T3_ORACLE_RE.search(prompt)
        if t3:
            return f"```python\n{t3.group(1)}\n```"
        t2 = _T2_ORACLE_RE.search(prompt)
        if t2:
            return f"LINES: {t2.group(1)}\nCWE: {t2.group(2)}\nCAUSE: oracle"
        # Промпт для T1 содержит блок ORACLE в конце — только для теста.
        m = re.search(r"ORACLE_TYPE=(\S+)\s+ORACLE_FIX=(.*?)(?:\n|$)", prompt)
        if not m:
            return "TYPE: unknown\nFIX: "
        return f"TYPE: {m.group(1)}\nFIX: {m.group(2).strip()}"


class NoisyModel(LLMClient):
    """Шумный baseline: случайно выбирает тип ошибки и коротко угадывает fix.

    Не читает промпт по существу — работает как «обезьянка с клавиатурой».
    Служит нижней границей: настоящая LLM обязана её обыгрывать.
    """

    name = "noisy-baseline"
    needs_oracle = True

    # Список типов ошибок, которые мы вообще ожидаем в T1.
    _KNOWN_TYPES = [
        "SyntaxError",
        "IndentationError",
        "NameError",
        "TypeError",
        "ZeroDivisionError",
        "E501",
        "unused-import",
        "bare-except",
        "dangerous-default-value",
        "singleton-comparison",
    ]

    # Правдоподобные «шаблоны» фиксов, из которых модель тянет случайно.
    _FIX_TEMPLATES = [
        "if x == 1:",
        "except Exception:",
        "if x is None:",
        "return a / b if b else 0",
        "    return x + 1",
        "",  # пустой fix — тоже валидный вариант (напр. удалить строку)
    ]

    def __init__(self, p_correct: float = 0.5, seed: int = 42) -> None:
        self.p_correct = p_correct
        self._rng = random.Random(seed)

    # Частые CWE для шума в T2 — правдоподобные, но в среднем неверные.
    _KNOWN_CWES = [
        "CWE-22",
        "CWE-78",
        "CWE-79",
        "CWE-89",
        "CWE-94",
        "CWE-95",
        "CWE-295",
        "CWE-338",
        "CWE-362",
        "CWE-367",
        "CWE-377",
        "CWE-476",
        "CWE-502",
        "CWE-532",
        "CWE-601",
        "CWE-732",
        "CWE-798",
        "CWE-916",
        "CWE-918",
        "CWE-1333",
    ]

    def complete(self, prompt: str) -> str:
        t3 = _T3_ORACLE_RE.search(prompt)
        if t3:
            return self._complete_t3(prompt, t3)
        t2 = _T2_ORACLE_RE.search(prompt)
        if t2:
            return self._complete_t2(prompt, t2)
        # Всегда пробуем прочитать эталон из oracle-блока — это наш способ
        # "притвориться" моделью с заданным качеством p_correct.
        m = re.search(r"ORACLE_TYPE=(\S+)\s+ORACLE_FIX=(.*?)(?:\n|$)", prompt)
        if m and self._rng.random() < self.p_correct:
            return f"TYPE: {m.group(1)}\nFIX: {m.group(2).strip()}"
        # Иначе — случайный правдоподобный шум.
        err_type = self._rng.choice(self._KNOWN_TYPES)
        fix = self._rng.choice(self._FIX_TEMPLATES)
        return f"TYPE: {err_type}\nFIX: {fix}"

    def _complete_t2(self, prompt: str, oracle: re.Match) -> str:
        if self._rng.random() < self.p_correct:
            return f"LINES: {oracle.group(1)}\nCWE: {oracle.group(2)}\nCAUSE: oracle"
        # Шум: случайная строка сниппета и случайный CWE из частых.
        n_lines = len(re.findall(r"^\d+\| ", prompt, re.MULTILINE)) or 1
        line = self._rng.randint(1, n_lines)
        cwe = self._rng.choice(self._KNOWN_CWES)
        return f"LINES: {line}\nCWE: {cwe}\nCAUSE: guess"

    def _complete_t3(self, prompt: str, oracle: re.Match) -> str:
        if self._rng.random() < self.p_correct:
            return f"```python\n{oracle.group(1)}\n```"
        # Шум: «модель не справилась» — вернула исходный код без изменений.
        # Тесты он проходит, но проще не стал, поэтому кейс не засчитается.
        source = _T3_SOURCE_RE.search(prompt)
        return f"```python\n{source.group(1) if source else ''}\n```"


def parse_t1_output(
    raw: str, snippet: str | None = None, *, expand_newlines: bool = True
) -> dict[str, str]:
    """Достаём из ответа модели тип ошибки и предложенный фикс.

    Модели не всегда пишут фикс одной строкой после `FIX:`. Разбираем:
      - обёртку в backticks (`code` или ```code```);
      - блок кода на следующих строках после `FIX:` — в ``` или без них;
      - буквальные `\\n` внутри строки;
      - целый исправленный сниппет вместо одной строки: если передан исходный
        snippet, берём единственную изменённую строку, а если строки только
        пропали — это удаление;
      - `DELETE` (удалить строку) -> пустой фикс, как в эталоне.
    """
    type_match = _TYPE_LINE_RE.search(raw)
    fix_match = _FIX_LINE_RE.search(raw)

    error_type = type_match.group(1).strip() if type_match else ""
    fix = fix_match.group(1).strip() if fix_match else ""

    from_block = False
    if fix_match and (not fix or fix.startswith("```")):
        block = _CODE_BLOCK_RE.search(raw, fix_match.start(1))
        if block:
            fix, from_block = block.group(1), True
        elif not fix:
            # код без ``` на строках после пустого `FIX:` — до следующего `KEY:`
            tail = raw[fix_match.end() :].lstrip("\n").split("\n")
            body = []
            for line in tail:
                if _KEY_LINE_RE.match(line):
                    break
                body.append(line)
            if any(line.strip() for line in body):
                fix, from_block = "\n".join(body), True
    if expand_newlines:
        fix = fix.replace("\\n", "\n")
    if snippet is not None and (from_block or "\n" in fix.strip("\n")):
        fix = _changed_line(fix, snippet)

    # снимаем ``` или ` вокруг фикса
    fix = fix.strip().strip("`").strip()
    if _DELETE_RE.fullmatch(fix):
        fix = ""

    return {"error_type": error_type, "fix": fix}


def _changed_line(block: str, snippet: str) -> str:
    """Модель вернула весь исправленный сниппет — достаём из него фикс."""
    # dedent: модель могла сдвинуть весь сниппет вправо, это не изменение
    lines = [ln for ln in textwrap.dedent(block).split("\n") if ln.strip()]
    original = snippet.split("\n")
    changed = [ln for ln in lines if ln not in original]
    if len(changed) == 1:
        return changed[0]
    if not changed and len(lines) < len([ln for ln in original if ln.strip()]):
        return ""  # ничего не изменено, строки только убраны — это удаление
    return block


# ---------------------------------------------------------------------------
# GigaChat: облачная модель Сбера. Бесплатный тариф для физлиц.
# Ключ читается из переменной окружения GIGACHAT_CREDENTIALS (см. .env).
# ---------------------------------------------------------------------------

import os


class GigaChatClient(LLMClient):
    """Клиент к GigaChat через официальный SDK."""

    def __init__(self, model: str = "GigaChat-2-Pro") -> None:
        from gigachat import GigaChat  # импорт внутри, чтобы harness работал без SDK

        credentials = os.environ.get("GIGACHAT_CREDENTIALS")
        if not credentials:
            raise RuntimeError(
                "GIGACHAT_CREDENTIALS не задан. "
                "Положи ключ в .env или переменную окружения."
            )
        from .giga_tls import giga_context

        self._giga = GigaChat(
            credentials=credentials,
            model=model,
            verify_ssl_certs=True,
            ssl_context=giga_context(),
        )
        self.name = f"gigachat:{model}"
        self.model_id = model

    def complete(self, prompt: str) -> str:
        from gigachat.models import Chat, Messages, MessagesRole

        response = self._giga.chat(
            Chat(
                model=self.model_id,
                messages=[
                    Messages(role=MessagesRole.SYSTEM, content=SYSTEM),
                    Messages(role=MessagesRole.USER, content=prompt),
                ],
                temperature=0.01,
                max_tokens=getattr(self, "answer_limit", None),
            )
        )
        if getattr(response, "usage", None):
            self.usage = (
                response.usage.model_dump()
                if hasattr(response.usage, "model_dump")
                else response.usage.dict()
            )
        return response.choices[0].message.content


# ---------------------------------------------------------------------------
# OpenAI-совместимые модели.
#
# Один класс покрывает и облако, и локальный инференс: OpenAI, OpenRouter,
# Ollama, llama.cpp, vLLM, LM Studio — все отдают /v1/chat/completions с
# одинаковым JSON. Разница только в base_url, поэтому SDK не нужен, хватает
# одного POST через httpx (он уже стоит как зависимость gigachat).
# ---------------------------------------------------------------------------


class OpenAIClient(LLMClient):
    """Клиент к любому OpenAI-совместимому endpoint'у.

    OpenAIClient("gpt-4o-mini")                                   # OpenAI
    OpenAIClient("qwen2.5-coder", base_url="http://localhost:11434/v1")  # Ollama
    """

    def __init__(
        self,
        model: str,
        base_url: str = "https://api.openai.com/v1",
        api_key: str | None = None,
        name: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        import httpx  # импорт внутри, чтобы harness работал без httpx

        key = api_key
        if key is None:
            key = (
                os.getenv("OPENAI_API_KEY", "")
                if base_url.rstrip("/") == "https://api.openai.com/v1"
                else os.getenv("LOCAL_LLM_API_KEY", "")
            )
        # Локальные серверы ключ не проверяют — пустой допустим.
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        self._url = base_url.rstrip("/") + "/chat/completions"
        self._http = httpx.Client(timeout=timeout, headers=headers)
        self.model_id = model
        self.name = name or f"openai:{model}"

    def complete(self, prompt: str) -> str:
        payload = {
            "model": self.model_id,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
        }
        if self.model_id.startswith("gpt-5.4"):
            payload.update(
                reasoning_effort="none",
                max_completion_tokens=getattr(self, "answer_limit", 1200),
            )
        elif self.model_id == "gpt-5-nano":
            payload.update(
                reasoning_effort="minimal",
                max_completion_tokens=getattr(self, "answer_limit", 1700),
            )
        elif not self.model_id.startswith(("gpt-5", "gpt-6", "o1", "o3", "o4")):
            payload["temperature"] = 0
        resp = self._http.post(self._url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        self.usage = data.get("usage") or {}
        self.actual_model = data.get("model", self.model_id)
        return data["choices"][0]["message"]["content"] or ""
