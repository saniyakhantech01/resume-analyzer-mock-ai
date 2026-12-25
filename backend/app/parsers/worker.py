import io
import resource
import sys
import zipfile

# Paths come from the parent interpreter. File content is only read on stdin.
sys.path.extend(sys.argv[2:])
resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
if sys.platform == "linux":
    resource.setrlimit(resource.RLIMIT_AS, (768 << 20, 768 << 20))


def read(data):
    if sys.argv[1] == ".pdf":
        import pymupdf

        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            if pdf.needs_pass or len(pdf) > 25:
                raise ValueError
            for page in pdf:
                yield page.get_text()
    else:
        from docx import Document
        from docx.table import Table

        with zipfile.ZipFile(io.BytesIO(data)) as z:
            items = z.infolist()
            if (
                len(items) > 500
                or sum(i.file_size for i in items) > 20000000
                or "word/document.xml" not in z.namelist()
            ):
                raise ValueError
            for i in items:
                if i.filename.endswith((".xml", ".rels")) and b"<!DOCTYPE" in z.read(i):
                    raise ValueError
        for item in Document(io.BytesIO(data)).iter_inner_content():
            if isinstance(item, Table):
                for row in item.rows:
                    yield " ".join(c.text for c in row.cells)
            else:
                yield item.text


try:
    text = ""
    for chunk in read(sys.stdin.buffer.read()):
        text += chunk + "\n"
        if len(text) > 60000:
            sys.exit(21)
    sys.stdout.buffer.write(text.strip().encode("utf-8"))
except (ImportError, MemoryError):
    sys.exit(30)
except Exception:  # noqa: BLE001 - withhold parser diagnostics from responses
    sys.exit(20)
