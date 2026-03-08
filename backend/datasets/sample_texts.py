"""
Sample texts representing different users/clients in the federated learning system.
Each client will train on their own private text data.
"""

CLIENT_TEXTS = {
    1: """
    My credit card pin is 1234. I love shopping online for electronics and books.
    Python is my favorite programming language. The weather is nice today.
    I enjoy coding in the afternoon. Machine learning is fascinating.
    Privacy is important for everyone. Federated learning is innovative.
    """,

    2: """
    I visited the bank today. My account number is 98765432.
    Coffee tastes better in the morning. I read three books last month.
    The password to my email is SecurePass123. Digital privacy matters.
    Artificial intelligence is changing the world. I love sci-fi movies.
    """,

    3: """
    Social media is both good and bad. I shared my thoughts on Twitter today.
    My phone number is 555-123-4567. The movie was incredible.
    Remote work has many advantages. Quantum computing excites me.
    Data privacy is a fundamental right. Encryption protects our secrets.
    """,

    4: """
    I worked on a project at my company. The team is collaborative.
    Shakespeare wrote amazing plays. I submitted my application yesterday.
    My address is 123 Main Street. Technology is evolving rapidly.
    Blockchain technology is revolutionary. Security should be paramount.
    """,

    5: """
    Traveling to new countries is an adventure. I booked a flight to Paris.
    My passport number is A123456789. Languages are beautiful to learn.
    Surfing is my favorite sport. The sunset was breathtaking.
    Neural networks mimic the brain. Data science is in high demand.
    """,

    6: """
    I graduated from university last year. My SSN is 123-45-6789.
    Cooking is therapeutic and fun. The recipe called for garlic and onions.
    Cloud computing offers scalability. Databases are crucial for apps.
    Cybersecurity threats are growing. Cryptography is essential for defense.
    """,

    7: """
    My favorite book is Dune by Frank Herbert. I read for hours last night.
    The API key for the service is sk_test_abcd1234efgh5678. Music heals.
    I practice yoga three times a week. Meditation brings peace.
    Algorithms optimize solutions. Big data requires careful analysis.
    """,

    8: """
    I invested in cryptocurrency last year. My Bitcoin wallet is 1A1z7agoat.
    Hiking through mountains refreshes my spirit. Nature is therapeutic.
    The secret code is 9876. Programming requires patience and logic.
    Deep learning models are powerful. Privacy-preserving tech is the future.
    """
}


def get_client_text(client_id: int) -> str:
    """Get the training text for a specific client."""
    return CLIENT_TEXTS.get(client_id, "").strip()


def tokenize_text(text: str, vocab_size: int = 5000) -> list:
    """
    Simple tokenization: split by whitespace and convert to token IDs.
    In production, use proper tokenizers (NLTK, BPE, etc.)
    """
    words = text.lower().split()
    # Simple hash-based token IDs (deterministic)
    tokens = [hash(word) % vocab_size for word in words]
    return tokens


def create_sequences(tokens: list, seq_length: int) -> tuple:
    """
    Create (input, target) sequences for language modeling.
    Input: sequence of N tokens
    Target: next token to predict
    Returns: (sequences, targets)
    """
    sequences, targets = [], []
    for i in range(len(tokens) - seq_length):
        sequences.append(tokens[i:i + seq_length])
        targets.append(tokens[i + seq_length])
    return sequences, targets
