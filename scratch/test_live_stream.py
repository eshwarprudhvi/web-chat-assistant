import time
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from api.app import app

def main():
    print("==================================================")
    print("LIVE STREAMING REQUEST TO /chat/stream")
    print("==================================================")
    with TestClient(app) as client:
        t0 = time.perf_counter()
        first_token_time = None
        token_count = 0
        tokens_received = []

        query = "How do I create a project?"
        print(f"Sending query: {query}\n")

        with client.stream("POST", "/chat/stream", json={"message": query}) as response:
            t_connected = time.perf_counter()
            assert response.status_code == 200, f"Expected 200, got {response.status_code}"
            print(f"Connection established in {(t_connected - t0)*1000:.2f} ms")
            print("Streaming tokens:\n---")

            current_event = "message"
            complete_data = None

            for line in response.iter_lines():
                if not line:
                    current_event = "message"
                    continue
                if line.startswith("event:"):
                    current_event = line.split(":", 1)[1].strip()
                elif line.startswith("data:"):
                    data_str = line.split(":", 1)[1].strip()
                    parsed = json.loads(data_str)
                    if current_event == "start":
                        print(f"[EVENT: start] conv_id={parsed.get('conversation_id')} turn={parsed.get('turn_count')}/{parsed.get('remaining_turns') + parsed.get('turn_count')}")
                    elif current_event == "token":
                        t_token = time.perf_counter()
                        if first_token_time is None:
                            first_token_time = t_token
                            ttft_ms = (t_token - t0) * 1000
                            print(f"\n>>> TIME TO FIRST TOKEN: {ttft_ms:.2f} ms <<<\n")
                        token_count += 1
                        sys.stdout.write(parsed.get("text", ""))
                        sys.stdout.flush()
                        tokens_received.append(parsed.get("text", ""))
                    elif current_event == "complete":
                        complete_data = parsed
                        t_complete = time.perf_counter()
                        print("\n---\n[EVENT: complete]")
                        print(f"Total time to complete: {(t_complete - t0)*1000:.2f} ms")
                        print("Structured metadata:")
                        print(f"  grounded: {parsed.get('grounded')}")
                        print(f"  navigation: {parsed.get('navigation')}")
                        print(f"  source_chunk_ids: {parsed.get('source_chunk_ids')}")

        t_total = time.perf_counter()
        print("\n==================================================")
        print("STREAMING PERFORMANCE SUMMARY")
        print("==================================================")
        if first_token_time:
            print(f"time_to_first_token_ms: {(first_token_time - t0)*1000:.2f} ms")
        print(f"total_request_ms:       {(t_total - t0)*1000:.2f} ms")
        print(f"total_tokens_emitted:   {token_count}")
        print(f"total_chars_emitted:    {len(''.join(tokens_received))}")
        print("==================================================")

if __name__ == "__main__":
    main()
