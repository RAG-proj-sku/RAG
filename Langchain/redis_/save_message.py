async def read_and_save(session_id, redis_client):
    import json
    session_id = f"message_store:{session_id}"

    items = redis_client.xrange(f"{session_id}_xadd", 0, '+')
    if not items:
        return

    message = ""
    for item in items:
        message += item[1].get(b'content', b'').decode('utf-8')

    if len(items) > 0: #처음 실행이나 세션 초기화시 필요
        entry = {
            "type": items[0][1].get(b'type', b'').decode('utf-8'),
            "data": {
                "content": message
            }
        }
        redis_client.lpush(session_id, json.dumps(entry))
    redis_client.delete(f"{session_id}_xadd")