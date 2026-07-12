"""
BM25 search engine using rank_bm25 and jieba for Chinese tokenization.
"""
import jieba
from rank_bm25 import BM25Okapi
from .models import Chunk


def tokenize(text):
    """使用jieba进行中文分词"""
    return [w for w in jieba.cut(text) if w.strip()]


class BM25Engine:
    """BM25全文检索引擎"""

    def __init__(self):
        self._bm25 = None
        self._corpus = []        # tokenized chunks
        self._chunk_ids = []     # chunk primary keys
        self._chunk_contents = []  # original text
        self._doc_map = {}       # doc_id -> set of chunk indices

    def build_index(self):
        """从数据库重建完整索引"""
        chunks = Chunk.objects.select_related('document').all().order_by('id')

        self._corpus = []
        self._chunk_ids = []
        self._chunk_contents = []
        self._doc_map = {}

        for chunk in chunks:
            tokens = tokenize(chunk.content)
            self._corpus.append(tokens)
            self._chunk_ids.append(chunk.id)
            self._chunk_contents.append({
                'content': chunk.content,
                'chunk_id': chunk.id,
                'document_id': chunk.document_id,
                'document_title': chunk.document.title,
                'chunk_index': chunk.chunk_index,
            })
            if chunk.document_id not in self._doc_map:
                self._doc_map[chunk.document_id] = []
            self._doc_map[chunk.document_id].append(len(self._corpus) - 1)

        if self._corpus:
            self._bm25 = BM25Okapi(self._corpus)
        else:
            self._bm25 = None

        return len(self._corpus)

    def search(self, query, top_k=3):
        """
        检索Top-K相关文本块

        Args:
            query: 查询文本
            top_k: 返回结果数

        Returns:
            list of dict: [{content, document_id, document_title, chunk_index, score}]
        """
        if not self._bm25 or not self._corpus:
            return []

        tokens = tokenize(query)
        if not tokens:
            return []

        scores = self._bm25.get_scores(tokens)

        # Get top_k indices
        indexed_scores = list(enumerate(scores))
        indexed_scores.sort(key=lambda x: x[1], reverse=True)

        results = []
        for idx, score in indexed_scores[:top_k]:
            if score > 0:
                chunk_info = self._chunk_contents[idx].copy()
                chunk_info['score'] = float(score)
                results.append(chunk_info)

        return results

    def add_chunks(self, chunk_list):
        """
        增量添加文本块到索引

        Args:
            chunk_list: list of Chunk objects
        """
        for chunk in chunk_list:
            tokens = tokenize(chunk.content)
            self._corpus.append(tokens)
            self._chunk_ids.append(chunk.id)
            self._chunk_contents.append({
                'content': chunk.content,
                'chunk_id': chunk.id,
                'document_id': chunk.document_id,
                'document_title': chunk.document.title,
                'chunk_index': chunk.chunk_index,
            })
            if chunk.document_id not in self._doc_map:
                self._doc_map[chunk.document_id] = []
            self._doc_map[chunk.document_id].append(len(self._corpus) - 1)

        # Rebuild BM25 with updated corpus
        if self._corpus:
            self._bm25 = BM25Okapi(self._corpus)

    def remove_document(self, doc_id):
        """从索引中移除指定文档的所有文本块"""
        if doc_id not in self._doc_map:
            return

        # Get indices to remove
        indices_to_remove = set(self._doc_map[doc_id])

        # Rebuild without removed chunks
        new_corpus = []
        new_chunk_ids = []
        new_chunk_contents = []
        new_doc_map = {}

        for i in range(len(self._corpus)):
            if i in indices_to_remove:
                continue
            new_corpus.append(self._corpus[i])
            new_chunk_ids.append(self._chunk_ids[i])
            new_chunk_contents.append(self._chunk_contents[i])
            doc_id_i = self._chunk_contents[i]['document_id']
            if doc_id_i not in new_doc_map:
                new_doc_map[doc_id_i] = []
            new_doc_map[doc_id_i].append(len(new_corpus) - 1)

        self._corpus = new_corpus
        self._chunk_ids = new_chunk_ids
        self._chunk_contents = new_chunk_contents
        self._doc_map = new_doc_map

        if self._corpus:
            self._bm25 = BM25Okapi(self._corpus)
        else:
            self._bm25 = None

    @property
    def chunk_count(self):
        return len(self._corpus)

    @property
    def document_count(self):
        return len(self._doc_map)
