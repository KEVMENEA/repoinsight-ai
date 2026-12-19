import json

from app.tools.github_tools import GitHubTools


tools = GitHubTools(
    owner="spring-projects",
    repo="spring-petclinic"
)

print("===== REPOSITORY INFORMATION =====")

info = tools.get_repository_info()

print(json.dumps(info, indent=2))


print("\n===== README =====")

readme = tools.get_readme()

print(readme[:1000])


print("\n===== ROOT FILES =====")

files = tools.list_repository_files()

print(json.dumps(files, indent=2))


print("\n===== POM.XML =====")

content = tools.read_file("pom.xml")

print(content[:1000])