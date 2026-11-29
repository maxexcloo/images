#!/usr/bin/env bash
# Manual check inside the running VM container; Recovery must also be inspected.
set -euo pipefail

kill -0 "$(cat "$REIMS_CTL_DATA_DIR/vms/mac/qemu.pid")"
python3 - <<'PY'
import asyncio
import base64
import json
import os
from pathlib import Path

import aiohttp

scheme = 'http' if os.environ['SELKIES_ENABLE_HTTPS'] == 'false' else 'https'
url = f"{scheme}://127.0.0.1:{os.environ['SELKIES_PORT']}/"
password_file = os.environ.get('SELKIES_BASIC_AUTH_PASSWORD_FILE')
password = (Path(password_file).read_bytes().rstrip(b'\n') if password_file
            else os.environ['SELKIES_BASIC_AUTH_PASSWORD'].encode())
token = base64.b64encode(b'ubuntu:' + password).decode()
headers = {'Authorization': 'Basic ' + token}

async def verify_stream():
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
        async with session.get(url) as response:
            if response.status != 401:
                raise AssertionError(f'Expected HTTP 401 without credentials, got {response.status}')
        async with session.get(url, headers=headers) as response:
            assert response.status == 200
            assert b'<html' in (await response.read()).lower()
        print(f'{scheme.upper()} browser authentication: passed')

        async with session.ws_connect(url + 'api/websockets', headers=headers) as client:
            await client.receive(timeout=10)
            await client.send_str('SETTINGS,' + json.dumps({
                'displayId': 'primary', 'initialClientWidth': 1280,
                'initialClientHeight': 720, 'manual_resolution': False,
                'framerate': 15, 'encoder': 'h264enc', 'video_crf': 25,
                'video_bitrate': 4000, 'audio_bitrate': 128000,
                'scaling_dpi': 96, 'displayPosition': 'right',
            }))
            async with asyncio.timeout(30):
                async for message in client:
                    if message.type == aiohttp.WSMsgType.BINARY:
                        data = message.data
                        if len(data) > 4 and data[0] == 0x04:
                            print('Authenticated WebSocket H.264 video frame: passed')
                            break
                else:
                    raise AssertionError('No H.264 video frame received')

        async with session.get(url + 'api/screenshot', headers=headers) as response:
            response.raise_for_status()
            data = await response.read()
        assert data.startswith(b'\x89PNG')
        Path('/tmp/macos-recovery.png').write_bytes(data)
        print('Screenshot: /tmp/macos-recovery.png; inspect it and interact with Recovery to complete the gate.')

asyncio.run(verify_stream())
PY
