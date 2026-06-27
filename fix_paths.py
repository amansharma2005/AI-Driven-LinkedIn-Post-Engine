# © Aman Sharma
import os

root_dir = r"C:\Users\welcome\Downloads\daily-linkedin-posts-pipeline\daily-linkedin-posts-pipeline"

replacements = [
    ("C:/Users/welcome/Downloads/daily-linkedin-posts-pipeline/daily-linkedin-posts-pipeline", root_dir.replace("\\", "/")),
    ("C:/Users/welcome/Downloads/daily-linkedin-posts-pipeline/daily-linkedin-posts-pipeline/carousel-routine", os.path.join(root_dir, "carousel-routine").replace("\\", "/")),
    ("C:/Users/welcome/Downloads/daily-linkedin-posts-pipeline/daily-linkedin-posts-pipeline/skills/branded-carousel", os.path.join(root_dir, "skills", "branded-carousel").replace("\\", "/")),
    ("C:/Users/welcome/Downloads", r"C:/Users/welcome/Downloads"),
    ("C:/Users/welcome", r"C:/Users/welcome"),
]

exclude_dirs = {".git", "node_modules", "sample-outputs"}

for dirpath, dirnames, filenames in os.walk(root_dir):
    # filter out excluded dirs
    dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
    for filename in filenames:
        if filename.endswith((".py", ".js", ".cjs", ".json", ".md", ".html")):
            filepath = os.path.join(dirpath, filename)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                
                original_content = content
                for old, new in replacements:
                    content = content.replace(old, new)
                    # Also try replacement with backslashes for some paths if needed, but forward slash is usually fine
                
                if content != original_content:
                    with open(filepath, "w", encoding="utf-8") as f:
                        f.write(content)
                    print(f"Updated paths in: {filepath}")
            except Exception as e:
                print(f"Error processing {filepath}: {e}")

print("Path fix completed!")
