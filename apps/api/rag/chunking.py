
class FixedSizeChunker:
    def __init__(
        self,
        chunk_size: int = 500,
        overlap: int = 100,
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("Invalid overlap")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[str]:
        chunks = []
        step = self.chunk_size - self.overlap

        for start in range(0, len(text), step):
            chunk = text[start:start + self.chunk_size]

            if chunk.strip():
                chunks.append(chunk)

            if start + self.chunk_size >= len(text):
                break

        return chunks
