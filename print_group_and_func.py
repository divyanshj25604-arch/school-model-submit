with open("all_unsolved_descriptions.txt") as f:
    text = f.read()

target_pghs = ["fui51ecgb9p4", "rtmnh2ybepgu", "2qcskyvf6wms", "ord01ap0yo7b", "0g1annys6490", "2s5ks82lozku", "wc5gi9opzglf", "2rruz4gc8ne6"]

blocks = text.split("============================================================\n")
for b in blocks:
    for tp in target_pghs:
        if f"PGH: {tp}" in b:
            print(f"################### PGH: {tp} ###################")
            print(b)
