import json
import random
from pathlib import Path
from src.tasks.task4_impact import graph


def write(folder, rows):
    root = Path("data") / folder
    root.mkdir(exist_ok=True)
    (root / "samples.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"
    )


def impacts():
    rng = random.Random(127)
    groups = [
        (
            "web",
            "tax cart price checkout invoice discount shipping total orders payment",
        ),
        (
            "ml",
            "scale train embed score transform predict split fit evaluate normalize",
        ),
        ("system", "read flush write merge encode decode collect pack compress export"),
    ]
    seen = set()
    for i in range(80):
        domain, pool = groups[i % 3]
        while True:
            n = rng.randint(5, 9)
            links = [rng.sample(range(j), rng.randint(0, min(3, j))) for j in range(n)]
            target = rng.randrange(n - 1)
            key = (target, tuple(tuple(sorted(x)) for x in links))
            if (
                key not in seen
                and any(target in x for x in links)
                and sum(map(len, links)) >= 4
            ):
                seen.add(key)
                break
        names = rng.sample(pool.split(), n)
        files = {}
        for j, name in enumerate(names):
            lines, terms = [], ["x"]
            for k in links[j]:
                fn = names[k]
                alias = fn if rng.random() < 0.6 else "call_" + fn
                lines.append(
                    f"from {fn} import {fn}" + (f" as {alias}" if alias != fn else "")
                )
                terms.append(f"{alias}(x)")
            lines += [f"def {name}(x):", "    return " + " + ".join(terms)]
            files[name + ".py"] = "\n".join(lines)
        edges = graph(files)
        assert set(edges) == {
            (names[j] + ".py", names[k] + ".py") for j in range(n) for k in links[j]
        }
        file = names[target] + ".py"
        changed = sorted({file} | {a for a, b in edges if b == file})
        snippet = "\n\n".join(f"# {p}\n{files[p]}" for p in sorted(files))
        yield dict(
            case_id=f"T4-{i + 1:03}",
            task="T4",
            language="python",
            prompt=f"Add a required argument mode to {names[target]}(x) in {file}.",
            expected=dict(files=changed, edges=edges),
            metadata=dict(
                snippet=snippet,
                source="synthetic",
                domain=domain,
                pattern="aliases" if " as " in snippet else "direct",
            ),
        )


# Each row contains an original standalone program and a draft reference.
algorithms = [
    (
        "a",
        "Find the maximum sum of a nonempty contiguous subarray by extending or restarting the running segment.",
        "n",
        "1",
        "best = cur = a[0]\nfor x in a[1:]:\n    cur = max(x, cur+x)\n    best = max(best, cur)\nreturn best".replace(
            "for x in a[1:]:", "for i in range(1,len(a)):\n    x = a[i]"
        ),
    ),
    (
        "a",
        "Compute the length of the longest strictly increasing subsequence using binary search over minimum tail values.",
        "n log n",
        "n",
        "from bisect import bisect_left\nt = []\nfor x in a:\n    i = bisect_left(t,x)\n    if i == len(t): t.append(x)\n    else: t[i] = x\nreturn len(t)",
    ),
    (
        "a, x",
        "Find the first index where the target can be inserted in a sorted array using binary search.",
        "log n",
        "1",
        "l,r = 0,len(a)\nwhile l < r:\n    m = (l+r)//2\n    if a[m] < x: l=m+1\n    else: r=m\nreturn l",
    ),
    (
        "a",
        "Sort the array in place by inserting each element into its sorted prefix and shifting larger elements right.",
        "n^2",
        "1",
        "for i in range(1,len(a)):\n    x,j=a[i],i\n    while j and a[j-1]>x:\n        a[j]=a[j-1]\n        j-=1\n    a[j]=x\nreturn a",
    ),
    (
        "a",
        "Find a majority element candidate by cancelling pairs of unequal elements without verifying the majority.",
        "n",
        "1",
        "k=0\nfor x in a:\n    if k==0: c=x\n    k+=1 if x==c else -1\nreturn c",
    ),
    (
        "a",
        "Return the unique unpaired integer using bitwise XOR when all other values occur twice.",
        "n",
        "1",
        "r=0\nfor x in a: r^=x\nreturn r",
    ),
    (
        "a, k",
        "Count contiguous subarrays whose sum equals k using prefix sum frequencies in a dictionary.",
        "n",
        "n",
        "d={0:1}\ns=r=0\nfor x in a:\n    s+=x\n    r+=d.get(s-k,0)\n    d[s]=d.get(s,0)+1\nreturn r",
    ),
    (
        "a",
        "Calculate trapped rainwater over nonnegative heights with two pointers and running boundary maxima.",
        "n",
        "1",
        "l,r=0,len(a)-1\nu=v=t=0\nwhile l<=r:\n    if a[l]<=a[r]:\n        u=max(u,a[l]); t+=u-a[l]; l+=1\n    else:\n        v=max(v,a[r]); t+=v-a[r]; r-=1\nreturn t",
    ),
    (
        "a",
        "Compute the largest container area between two heights by moving the shorter boundary inward.",
        "n",
        "1",
        "l,r,t=0,len(a)-1,0\nwhile l<r:\n    t=max(t,(r-l)*min(a[l],a[r]))\n    if a[l]<a[r]: l+=1\n    else: r-=1\nreturn t",
    ),
    (
        "a",
        "Return the next strictly greater value on the right for every element using a decreasing stack.",
        "n",
        "n",
        "r=[None]*len(a)\ns=[]\nfor i,x in enumerate(a):\n    while s and a[s[-1]]<x: r[s.pop()]=x\n    s.append(i)\nreturn r",
    ),
    (
        "a",
        "Find the length of the longest substring without repeated characters using a sliding window and last positions.",
        "n",
        "n",
        "d={}\nl=r=0\nfor i,x in enumerate(a):\n    l=max(l,d.get(x,-1)+1)\n    d[x]=i\n    r=max(r,i-l+1)\nreturn r",
    ),
    (
        "a",
        "Build the prefix function storing the longest proper prefix that is also a suffix of each prefix.",
        "n",
        "1",
        "p=[0]*len(a)\nfor i in range(1,len(a)):\n    j=p[i-1]\n    while j and a[i]!=a[j]: j=p[j-1]\n    p[i]=j+(a[i]==a[j])\nreturn p",
    ),
    (
        "a",
        "Compute the product of all elements except the current one using left and right running products.",
        "n",
        "1",
        "r=[1]*len(a)\np=1\nfor i,x in enumerate(a):\n    r[i]=p; p*=x\np=1\nfor i in reversed(range(len(a))):\n    r[i]*=p; p*=a[i]\nreturn r",
    ),
    (
        "a, b",
        "Compute Levenshtein edit distance by dynamic programming with only two rows of intermediate distances.",
        "n m",
        "m",
        "r=list(range(len(b)+1))\nfor i,x in enumerate(a,1):\n    t=[i]\n    for j,y in enumerate(b,1): t.append(min(t[-1]+1,r[j]+1,r[j-1]+(x!=y)))\n    r=t\nreturn r[-1]",
    ),
    (
        "a, b",
        "Compute the length of the longest common subsequence using a full dynamic programming table.",
        "n m",
        "n m",
        "d=[[0]*(len(b)+1) for _ in range(len(a)+1)]\nfor i,x in enumerate(a,1):\n    for j,y in enumerate(b,1):\n        d[i][j]=d[i-1][j-1]+1 if x==y else max(d[i-1][j],d[i][j-1])\nreturn d[-1][-1]",
    ),
    (
        "a, x",
        "Find two indices whose values sum to the target using a dictionary of previous values.",
        "n",
        "n",
        "d={}\nfor i,v in enumerate(a):\n    if x-v in d: return d[x-v],i\n    d[v]=i",
    ),
    (
        "a",
        "Find the length of the longest consecutive integer sequence by expanding only from sequence starts in a set.",
        "n",
        "n",
        "s=set(a)\nr=0\nfor x in s:\n    if x-1 in s: continue\n    y=x\n    while y in s: y+=1\n    r=max(r,y-x)\nreturn r",
    ),
    (
        "a",
        "Compute the maximum sum of nonadjacent array entries allowing an empty selection using two running states.",
        "n",
        "1",
        "p=q=0\nfor x in a: p,q=q,max(q,p+x)\nreturn q",
    ),
    (
        "a",
        "Find the best profit from a single buy followed by a sale by tracking the minimum price so far.",
        "n",
        "1",
        "p=a[0]\nr=0\nfor x in a:\n    p=min(p,x)\n    r=max(r,x-p)\nreturn r",
    ),
    (
        "a",
        "Find an equilibrium index where the sum on the left equals the sum on the right.",
        "n",
        "1",
        "r=sum(a)\nl=0\nfor i,x in enumerate(a):\n    r-=x\n    if l==r: return i\n    l+=x\nreturn -1",
    ),
    (
        "a",
        "Compute all pairs shortest path distances in place using each vertex as an intermediate vertex.",
        "n^3",
        "1",
        "for k in range(len(a)):\n    for i in range(len(a)):\n        for j in range(len(a)): a[i][j]=min(a[i][j],a[i][k]+a[k][j])\nreturn a",
    ),
    (
        "a",
        "Rotate a square matrix clockwise by ninety degrees in place by transposing then reversing each row.",
        "n^2",
        "1",
        "for i in range(len(a)):\n    for j in range(i): a[i][j],a[j][i]=a[j][i],a[i][j]\nfor row in a: row.reverse()\nreturn a",
    ),
    (
        "a",
        "Find a peak index by binary search comparing the middle element with its right neighbor.",
        "log n",
        "1",
        "l,r=0,len(a)-1\nwhile l<r:\n    i=(l+r)//2\n    if a[i]<a[i+1]: l=i+1\n    else: r=i\nreturn l",
    ),
    (
        "a",
        "Compute the maximum length of a palindromic substring by expanding around odd and even centers.",
        "n^2",
        "1",
        "best=0\nfor i in range(len(a)):\n    for j in (i,i+1):\n        l,r=i,j\n        while l>=0 and r<len(a) and a[l]==a[r]: l-=1; r+=1\n        best=max(best,r-l-1)\nreturn best",
    ),
    (
        "a",
        "Partition an array of zeros ones and twos in place with three pointers using the Dutch national flag algorithm.",
        "n",
        "1",
        "i=j=0\nk=len(a)-1\nwhile j<=k:\n    if a[j]==0:\n        a[i],a[j]=a[j],a[i]; i+=1; j+=1\n    elif a[j]==2:\n        a[k],a[j]=a[j],a[k]; k-=1\n    else: j+=1\nreturn a",
    ),
]


def explanations():
    for i, (args, summary, time, space, body) in enumerate(algorithms, 1):
        code = f"def f({args}):\n    " + body.replace("\n", "\n    ")
        compile(code, "<algorithm>", "exec")
        prompt = "Use n=len(a), m=len(b) if present. Matrices are square. Assume valid inputs."
        if i == 12:
            prompt += " The returned array is output space."
        yield dict(
            case_id=f"T5-{i:03}",
            task="T5",
            language="python",
            prompt=prompt,
            expected=dict(summary=summary, time=f"O({time})", space=f"O({space})"),
            metadata=dict(
                snippet=code, domain="algorithms", source="original", review="pending"
            ),
        )


if __name__ == "__main__":
    write("task4_impact", impacts())
    write("task5_explain", explanations())
