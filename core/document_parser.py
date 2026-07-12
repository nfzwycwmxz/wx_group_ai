"""
Document parser: extract text from PDF/DOCX/TXT and split into chunks.
"""
import os
import fitz  # PyMuPDF
from docx import Document as DocxDocument
from django.utils import timezone
from .models import Document, Chunk


def parse_pdf(file_path):
    """从PDF文件提取文本"""
    text_parts = []
    with fitz.open(file_path) as doc:
        for page in doc:
            text_parts.append(page.get_text())
    return '\n'.join(text_parts)


def parse_docx(file_path):
    """从DOCX文件提取文本"""
    doc = DocxDocument(file_path)
    text_parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            text_parts.append(para.text)
    # Also extract text from tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text_parts.append(cell.text)
    return '\n'.join(text_parts)


def parse_txt(file_path):
    """从TXT文件提取文本"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def parse_document(file_path, file_type):
    """根据文件类型调用对应的解析器"""
    if file_type == 'pdf':
        return parse_pdf(file_path)
    elif file_type == 'docx':
        return parse_docx(file_path)
    elif file_type == 'txt':
        return parse_txt(file_path)
    else:
        raise ValueError(f'不支持的文件类型: {file_type}')


def chunk_text(text, chunk_size=500, overlap=50):
    """
    将文本切分为固定大小的块，带重叠区域。

    Args:
        text: 原始文本
        chunk_size: 每块字符数
        overlap: 相邻块的重叠字符数

    Returns:
        list of dict: [{content, chunk_index, token_count}]
    """
    text = text.strip()
    if not text:
        return []

    chunks = []
    start = 0
    idx = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append({
                'content': chunk,
                'chunk_index': idx,
                'token_count': len(chunk),
            })
            idx += 1
        start = end - overlap

    return chunks


def process_document(doc_id):
    """
    完整处理文档: 解析 → 分块 → 存入数据库

    Args:
        doc_id: Document的主键ID

    Returns:
        int: 生成的文本块数量
    """
    doc = Document.objects.get(id=doc_id)

    # Update status to processing
    doc.status = 'processing'
    doc.save()

    try:
        # Parse document
        text = parse_document(doc.file_path, doc.file_type)

        # Split into chunks
        chunks_data = chunk_text(text)

        # Delete old chunks if any
        Chunk.objects.filter(document=doc).delete()

        # Create chunk records
        chunk_objs = []
        for cd in chunks_data:
            chunk_objs.append(Chunk(
                document=doc,
                content=cd['content'],
                chunk_index=cd['chunk_index'],
                token_count=cd['token_count'],
            ))
        if chunk_objs:
            Chunk.objects.bulk_create(chunk_objs)

        # Update document status
        doc.chunk_count = len(chunks_data)
        doc.status = 'ready'
        doc.processed_at = timezone.now()
        doc.save()

        return len(chunks_data)

    except Exception as e:
        doc.status = 'error'
        doc.error_message = str(e)
        doc.save()
        raise
