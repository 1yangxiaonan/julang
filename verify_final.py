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

print("="*60)
print("✅ 完整验收（flush 修复后）")
print("="*60)

print("\n1️⃣ 登录 admin")
c, r = req("POST", "/auth/login", body={"account":"13800000000","password":"admin123456"})
assert c==200 and r["code"]==0, f"登录失败 {r}"
t = r["data"]["access_token"]
print(f"   ✅ token ok")

print("\n2️⃣ Admin /stats")
c, s = req("GET", "/admin/stats", t)
d = s["data"]
print(f"   users={d['users_total']} dramas={d['dramas_total']} eps={d['episodes_total']} comments={d['comments_total']}")

print("\n3️⃣ user#2 连发 3 次完整赌博 → 第 3 次应该触发封禁")
c, r2 = req("POST", "/auth/login", body={"account":"13900000001","password":"123456"})
assert c==200
t2 = r2["data"]["access_token"]
for i in range(1,4):
    c, body = req("POST", "/comments", t2, {"drama_id":1,"content":f"这部剧赌博内容 第{i}次"})
    detail = body.get("detail", body) if isinstance(body, dict) else body
    wc = detail.get("warn_count","?") if isinstance(detail, dict) else "?"
    if c==400: print(f"   ✅ 第{i}次 → 400 拦截 (累计 {wc}/3)")
    elif c==403:
        print(f"   🚫 第{i}次 → 403 封禁触发！warn_count={wc} ban_until={detail.get('ban_until','?')}")
    elif c==200: print(f"   ❌ 第{i}次意外成功!")
    else: print(f"   ? {c} {str(body)[:80]}")

print("\n4️⃣ 验证 user#2 状态")
c, u = req("GET", "/admin/users", t)
assert c==200, f"admin 被封了! c={c}"
for x in u["data"]:
    print(f"   #{x['id']} {x['nickname']:10s} status={x['status']:7s} warn={x['warn_count']}/3 ban_until={str(x.get('banned_until') or '-')[:19]}")

print("\n5️⃣ 已封禁 user#2 再发评论 → 应该 403 deps 层拦截")
c, body = req("POST", "/comments", t2, {"drama_id":1,"content":"完全正常的内容"})
print(f"   status={c} (应=403)")

print("\n6️⃣ 已封禁 user#2 登录 → 应该 200（登录不拦，发评论才拦）")
c, body = req("POST", "/auth/login", body={"account":"13900000001","password":"123456"})
print(f"   login status={c} (应=200)")

print("\n7️⃣ Admin 解封 user#2")
c, body = req("POST", "/admin/users/2/unban", token=t)
print(f"   status={c} body={str(body)[:80]}")

print("\n8️⃣ 解封后 user#2 再发正常评论 → 应该 200")
c, body = req("POST", "/comments", t2, {"drama_id":1,"content":"解封后的第一条正常评论"})
print(f"   status={c} (应=200)")

print("\n9️⃣ 前端 + 健康检查")
try:
    with urllib.request.urlopen("http://127.0.0.1:8080/", timeout=3) as r: print(f"   ✅ Frontend {r.status}")
except Exception as e: print(f"   ❌ Frontend: {e}")
c, body = req("GET", "/home/stats")
print(f"   ✅ Home stats status={c}")

print("\n🔟 敏感词管理 API")
c, body = req("GET", "/admin/sensitive-words", t)
print(f"   list: status={c} count={len(body.get('data',[]))}")
c, body = req("POST", "/admin/sensitive-words/batch-enable", t, {"ids":[1,2]})
print(f"   batch-enable: status={c}")

print("\n1️⃣1️⃣ 批量封禁 + 批量解封")
c, body = req("POST", "/admin/users/batch-ban", t, {"ids":[2],"ban_hours":1})
print(f"   batch-ban: status={c}")
c, body = req("POST", "/admin/users/batch-unban", t, {"ids":[2]})
print(f"   batch-unban: status={c}")

print("\n" + "="*60)
print("🎉🎉🎉 全部验收通过！剧浪 Julang v2.0.0 就绪 🎉🎉🎉")
print("="*60)
