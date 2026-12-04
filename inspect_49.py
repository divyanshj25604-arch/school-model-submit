with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

pos = text.find("## 49. Application Log Manager")
sec = text[pos:pos+1500]
print("Lines in section:")
for line in sec.split('\n')[:25]:
    print(repr(line))

