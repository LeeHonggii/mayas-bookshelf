from konlpy.tag import Okt
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

def summarize_text(input_text):
    okt = Okt()
    words = okt.morphs(input_text)
    words_joined = ' '.join(words)

    parser = PlaintextParser.from_string(words_joined, Tokenizer('english'))
    summarizer = LsaSummarizer()
    summary = summarizer(parser.document, 3)  # Summarize to 3 sentences

    return ' '.join(str(sentence) for sentence in summary)