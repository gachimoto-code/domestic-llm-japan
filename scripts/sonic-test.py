import asyncio, base64, json, sys, uuid
from aws_sdk_bedrock_runtime.client import BedrockRuntimeClient
from aws_sdk_bedrock_runtime.config import Config
from aws_sdk_bedrock_runtime.models import (
    InvokeModelWithBidirectionalStreamOperationInput,
    InvokeModelWithBidirectionalStreamInputChunk,
    BidirectionalInputPayloadPart,
)
from smithy_aws_core.identity import EnvironmentCredentialsResolver

async def run(model_id):
    client = BedrockRuntimeClient(config=Config(
        endpoint_uri="https://bedrock-runtime.ap-northeast-1.amazonaws.com",
        region="ap-northeast-1",
        aws_credentials_identity_resolver=EnvironmentCredentialsResolver(),
    ))
    stream = await client.invoke_model_with_bidirectional_stream(
        InvokeModelWithBidirectionalStreamOperationInput(model_id=model_id)
    )
    prompt = str(uuid.uuid4()); sys_c = str(uuid.uuid4()); user_c = str(uuid.uuid4())
    pcm = open('/home/hatch/workspace/bedrock-jp-test/konnichiwa.pcm','rb').read()
    # pad 1s silence at end for VAD
    pcm += b'\x00\x00' * 16000
    events = [
        {"event": {"sessionStart": {"inferenceConfiguration": {"maxTokens": 256, "topP": 0.9, "temperature": 0.7}}}},
        {"event": {"promptStart": {"promptName": prompt,
            "textOutputConfiguration": {"mediaType": "text/plain"},
            "audioOutputConfiguration": {"mediaType": "audio/lpcm", "sampleRateHertz": 24000, "sampleSizeBits": 16, "channelCount": 1, "voiceId": "matthew", "encoding": "base64", "audioType": "SPEECH"}}}},
        {"event": {"contentStart": {"promptName": prompt, "contentName": sys_c, "type": "TEXT", "interactive": True, "role": "SYSTEM",
            "textInputConfiguration": {"mediaType": "text/plain"}}}},
        {"event": {"textInput": {"promptName": prompt, "contentName": sys_c, "content": "You are a friendly assistant."}}},
        {"event": {"contentEnd": {"promptName": prompt, "contentName": sys_c}}},
        {"event": {"contentStart": {"promptName": prompt, "contentName": user_c, "type": "AUDIO", "interactive": True, "role": "USER",
            "audioInputConfiguration": {"mediaType": "audio/lpcm", "sampleRateHertz": 16000, "sampleSizeBits": 16, "channelCount": 1, "audioType": "SPEECH", "encoding": "base64"}}}},
    ]
    async def send(ev):
        await stream.input_stream.send(InvokeModelWithBidirectionalStreamInputChunk(
            value=BidirectionalInputPayloadPart(bytes_=json.dumps(ev).encode())))
    for ev in events:
        await send(ev)
    # audio chunks 1024 samples
    for i in range(0, len(pcm), 2048):
        chunk = base64.b64encode(pcm[i:i+2048]).decode()
        await send({"event": {"audioInput": {"promptName": prompt, "contentName": user_c, "content": chunk}}})
        await asyncio.sleep(0.02)
    await send({"event": {"contentEnd": {"promptName": prompt, "contentName": user_c}}})
    await send({"event": {"promptEnd": {"promptName": prompt}}})
    await send({"event": {"sessionEnd": {}}})

    texts = []
    try:
        async with asyncio.timeout(30):
            async for event in stream.output_stream:
                if event.value and event.value.bytes_:
                    data = json.loads(event.value.bytes_.decode())
                    ev = data.get('event', {})
                    for k, v in ev.items():
                        if k == 'textOutput':
                            texts.append((v.get('role'), v.get('content')))
                        elif k not in ('audioOutput',):
                            print(' ', k, str(v)[:200])
    except asyncio.TimeoutError:
        print('  (30s timeout waiting output)')
    print(model_id, 'TEXTS:', texts)

async def main():
    for mid in sys.argv[1:]:
        try:
            await run(mid)
        except Exception as e:
            print(mid, 'ERROR', type(e).__name__, str(e)[:400])

asyncio.run(main())
