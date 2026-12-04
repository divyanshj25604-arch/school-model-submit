import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'yeroulo9dzig'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

schema_code = """datasource db {
    url      = env("DATABASE_URL")
    provider = "mysql"
}

generator client {
    provider = "prisma-client-js"
}

model User {
    id       Int    @id @default(autoincrement())
    name     String @db.VarChar(100)
    email    String @unique @db.VarChar(100)
    password String @db.VarChar(255)
}
"""

migration_sql = """-- CreateTable
CREATE TABLE `User` (
    `id` INTEGER NOT NULL AUTO_INCREMENT,
    `name` VARCHAR(100) NOT NULL,
    `email` VARCHAR(100) NOT NULL,
    `password` VARCHAR(255) NOT NULL,

    UNIQUE INDEX `User_email_key`(`email`),
    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
"""

migration_toml = """[migration]
id = "20240101000000_init"
applied_at = 2024-01-01T00:00:00.000Z
"""

actions = [
    {'action': 'update', 'file_path': 'schema.prisma', 'content': schema_code},
    {'action': 'create', 'file_path': 'prisma/schema.prisma', 'content': schema_code},
    {'action': 'create', 'file_path': 'prisma/migrations/20240101000000_init/migration.sql', 'content': migration_sql},
    {'action': 'create', 'file_path': 'migrations/20240101000000_init/migration.sql', 'content': migration_sql}
]

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing_paths = set(f['path'] for f in tree)

final_actions = []
for a in actions:
    act = 'update' if a['file_path'] in existing_paths else 'create'
    final_actions.append({'action': act, 'file_path': a['file_path'], 'content': a['content']})

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Apply migration for User table', 'actions': final_actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed Migrations files!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for Migrations!")

