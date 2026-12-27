from redis_client import r

script = """
local value = redis.call("INCR", KEYS[1])
return value
"""

result = r.eval(script,1,"test:lua_counter")
print(result)