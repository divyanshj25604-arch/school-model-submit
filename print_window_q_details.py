with open("all_unsolved_descriptions.txt") as f:
    text = f.read()

target_pghs = ["trypbb3xzv2d", "5a48b7gzaffz", "j8vxqmn6isk4", "612zpg8nczeb", "qbpytr313ali", "pp8i7r036j2b", "mwn6tidel3r3", "ei7ha862ahnl"]

blocks = text.split("============================================================\n")
for b in blocks:
    for tp in target_pghs:
        if f"PGH: {tp}" in b:
            print(f"################### PGH: {tp} ###################")
            print(b)
