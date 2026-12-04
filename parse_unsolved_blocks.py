with open("all_unsolved_descriptions.txt") as f:
    text = f.read()

blocks = text.split("============================================================\n")
for i, b in enumerate(blocks):
    lines = b.strip().split("\n")
    if len(lines) > 0 and lines[0].startswith("==="):
        header = lines[0]
        print(f"[{i}] {header}")
        # print first 15 lines of question text
        for line in lines[1:25]:
            print("  ", line)
        print("-" * 50)
