"""Чтение контрактов React из HTML-ответов Django."""

import json
import re


def payload(test, response, script_id='runc-react-data', *, status=200):
    test.assertEqual(response.status_code, status)
    match = re.search(
        rf'<script id="{re.escape(script_id)}" type="application/json">(.*?)</script>',
        response.content.decode(), re.S,
    )
    test.assertIsNotNone(match, f'Ответ не содержит json_script #{script_id}')
    data = json.loads(match.group(1))
    test.assertEqual(data['schema'], 1)
    return data
