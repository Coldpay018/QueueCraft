from redis_client import r

r.zadd("test_python_queue",{"job:1":3})
r.zadd("test_python_queue",{"job:2":1})
r.zadd("test_python_queue",{"job:3":2})

print(r.zpopmin("test_python_queue"))

print(r.zpopmin("test_python_queue"))
print(r.zpopmin("test_python_queue"))

print(r.zpopmin("test_python_queue"))