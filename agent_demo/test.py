import email
from bs4 import BeautifulSoup

def parse_mhtml_all(filepath: str) -> str:
    with open(filepath, 'rb') as f:
        msg = email.message_from_bytes(f.read())

    parts = list(msg.walk())
    all_text = []

    for i, part in enumerate(parts):
        if part.get_content_type() == 'text/html' and i > 1:
            payload = part.get_payload(decode=True)
            if not payload:
                continue
            html = payload.decode('utf-8', errors='ignore')
            soup = BeautifulSoup(html, 'html.parser')
            text = soup.get_text(separator='\n', strip=True)
            lines = [l for l in text.split('\n') if l.strip()]
            all_text.extend(lines)

    return '\n'.join(all_text)


# 测试
text = parse_mhtml_all("./agent_demo/6.mhtml")
print(text)

# 同时保存到文件方便查看
with open("output.txt", "w", encoding="utf-8") as f:
    f.write(text)
print("\n已保存到 output.txt")