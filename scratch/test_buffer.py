DELIMITER = "---METADATA---"

def process_stream(chunks):
    buffer = ""
    found_delimiter = False
    tokens_emitted = []
    metadata_collected = ""

    for chunk in chunks:
        if found_delimiter:
            metadata_collected += chunk
            continue

        buffer += chunk
        if DELIMITER in buffer:
            parts = buffer.split(DELIMITER, 1)
            if parts[0]:
                tokens_emitted.append(parts[0])
            found_delimiter = True
            metadata_collected += parts[1]
            buffer = ""
        else:
            held = 0
            for k in range(min(len(buffer), len(DELIMITER)), 0, -1):
                if DELIMITER.startswith(buffer[-k:]):
                    held = k
                    break
            if held > 0:
                emit = buffer[:-held]
                buffer = buffer[-held:]
            else:
                emit = buffer
                buffer = ""
            if emit:
                tokens_emitted.append(emit)

    if not found_delimiter and buffer:
        tokens_emitted.append(buffer)

    return "".join(tokens_emitted), metadata_collected

# Case 1: Split directly inside delimiter
chunks1 = ["To create a project, ", "navigate to ", "/app/projects.\n\n", "---", "METADATA---\n", '{"grounded": true}']
ans1, meta1 = process_stream(chunks1)
assert ans1 == "To create a project, navigate to /app/projects.\n\n"
assert meta1.strip() == '{"grounded": true}'

# Case 2: No delimiter at all
chunks2 = ["Hello world, this is a plain message."]
ans2, meta2 = process_stream(chunks2)
assert ans2 == "Hello world, this is a plain message."
assert meta2 == ""

# Case 3: False alarm (dashes that are not the delimiter)
chunks3 = ["Option 1 -- ", "detail", "\nOption 2 --- ", "detail"]
ans3, meta3 = process_stream(chunks3)
assert ans3 == "Option 1 -- detail\nOption 2 --- detail"
assert meta3 == ""

print("All buffering tests passed cleanly!")
