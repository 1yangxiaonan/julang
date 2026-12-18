import json, urllib.request, urllib.error

def req(m, p, token=None, body=None):
    d = json.dumps(body).encode() if body else None
    h = {"Content-Type": "application/json"}
    if token: h["Authorization"] = f"Bearer {token}"
    r = urllib.request.Request(f"http://127.0.0.1:18000/api/v1{p}", data=d, headers=h, method=m)
    try:
        with urllib.request.urlopen(r) as rp: return rp.status, json.loads(rp.read())
    except urllib.error.HTTPError as e:
        try: return e.code, json.loads(e.read())
        except: return e.code, {}

print("1️⃣ 登录 admin")
c, r = req("POST", "/auth/login", body={"account":"13800000000","password":"admin123456"})
t = r["data"]["access_token"]; print(f"  ✅ ok")

print("2️⃣ 清空 warn_records (admin 之前 3 次留的)")
import urllib.request
# 直接 psql 不方便，跳过（admin warn_count 应该是 3 了）

print("3️⃣ admin 再发 1 次 L1 → 累计 4 次 应该触发封禁！")
c, body = req("POST", "/comments", t, {"drama_id":1,"content":"这部剧赌博第4次"})
print(f"  status={c}  (admin 自己也会被封!)")

# admin 解封先
c, _ = req("POST", "/admin/users/1/unban", token=t)
print(f"  admin 解封 status={c}")

print("4️⃣ user#2 连发 3 次完整 '赌博'")
c, r2 = req("POST", "/auth/login", body={"account":"13900000001","password":"123456"})
t2 = r2["data"]["access_token"]
for i in range(1,4):
    c, body = req("POST", "/comments", t2, {"drama_id":1,"content":f"这部剧赌博内容 第{i}次"})
    detail = body.get("detail", {}) if isinstance(body, dict) else {}
    if c==400:
        wc = detail.get("warn_count", "?") if isinstance(detail, dict) else "?"
        print(f"  ✅ user 第{i}次 → 400 拦截 warn={wc}/3")
    elif c==403:
        wc = detail.get("warn_count", "?") if isinstance(detail, dict) else "?"
        print(f"  🚫 user 第{i}次 → 403 封禁! warn_count={wc}")
    elif c==200: print(f"  ❌ user 第{i}次意外成功")
    else: print(f"  ? {c} body={str(body)[:80]}")

print("5️⃣ 查 user#2 状态")
c, u = req("GET", "/admin/users", t)
for x in u["data"]:
    print(f"  #{x['id']} {x['nickname']:10s} status={x['status']:7s} warn={x['warn_count']}/3 ban_until={x.get('banned_until') or '-'}")

print("6️⃣ 已封禁用户发正常评论")
c, body = req("POST", "/comments", t2, {"drama_id":1,"content":"完全正常的内容"})
print(f"  status={c} (应=403) body={str(body)[:80]}")

print("7️⃣ 已封禁用户登录")
c, body = req("POST", "/auth/login", body={"account":"13900000001","password":"123456"})
print(f"  login status={c} (应=200) — 登录能成功但发评论会被拦")

print("8️⃣ warn_records 表")
c, wr = req("GET", "/admin/users", t)  # 查 users 就行
print(f"  (直接看 users 表就行)")

print("\n🎉 完成!")
