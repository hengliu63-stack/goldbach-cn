import json, time, sys
from math import isqrt

LIMIT = int(sys.argv[1]) if len(sys.argv)>1 else 1_000_000

t0=time.time()
# sieve of Eratosthenes, bytearray
n=LIMIT
is_prime=bytearray(b'\x01')*(n+1)
is_prime[0:2]=b'\x00\x00'
for i in range(2,isqrt(n)+1):
    if is_prime[i]:
        step=i; start=i*i
        is_prime[start:n+1:step]=b'\x00'*(((n-start)//step)+1)
primes=[i for i, v in enumerate(is_prime) if v]
t_sieve=time.time()-t0

# verify each even >=4: find smallest prime pair p <= q, p+q=N
t1=time.time()
count=0
max_gap_prime=None
hardest=None  # even requiring scanning most primes
records=[]
for N in range(4, n+1, 2):
    tries=0
    for p in primes:
        if p> N//2: break
        tries+=1
        if is_prime[N-p]:
            count+=1
            if hardest is None or tries>hardest[1]:
                hardest=(N,tries,p,N-p)
            if N in (100,1000,10000,100000,1000000):
                records.append({"n":N,"p":p,"q":N-p})
            break
    else:
        print("COUNTEREXAMPLE", N); sys.exit(1)
t_verify=time.time()-t1

# big showcase evens via deterministic Miller-Rabin for 64-bit + pair search
def is_prime_big(x):
    if x<2: return False
    small=[2,3,5,7,11,13,17,19,23,29,31,37]
    for p in small:
        if x%p==0: return x==p
    d=x-1; r=0
    while d%2==0: d//=2; r+=1
    for a in [2,325,9375,28178,450775,9780504,1795265022]:
        if a%x==0: continue
        v=pow(a,d,x)
        if v in (1,x-1): continue
        for _ in range(r-1):
            v=v*v%x
            if v==x-1: break
        else: return False
    return True

big=[]
for N in [10**12+100, 10**15+50, 10**18+1000, 999999999999999998]:
    # need even
    if N%2: N+=1
    p=3
    while True:
        if is_prime_big(p) and is_prime_big(N-p):
            big.append({"n":N,"p":p,"q":N-p}); break
        p+=2 if p>2 else 1

out={
 "limit": LIMIT,
 "evens_verified": count,
 "counterexamples": 0,
 "primes_up_to_limit": len(primes),
 "hardest_even": {"n": hardest[0], "tries": hardest[1], "p": hardest[2], "q": hardest[3]},
 "sample_records": records,
 "big_showcase": big,
 "sieve_seconds": round(t_sieve,2),
 "verify_seconds": round(t_verify,2),
 "total_seconds": round(time.time()-t0,2),
}
print(json.dumps(out, ensure_ascii=False, indent=1))
with open("/home/hatch/workspace/goldbach-cn/first-run.json","w") as f: json.dump(out,f,ensure_ascii=False,indent=1)
