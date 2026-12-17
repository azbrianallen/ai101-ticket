# \projects\ai101\ai101-ticket-triage\final_eval.py

from tickets import load_tickets
from vectors import build_vocabulary, bag_of_words
from classifier import predict_knn
from tune import count_misses

if __name__ == "__main__":
    train_tickets = load_tickets("train")
    test_tickets = load_tickets("test")

    # Fit vocabulary and bag-of-words vectors on all 240 training tickets
    train_texts = [ticket["text"] for ticket in train_tickets]
    vocab = build_vocabulary(train_texts)
    train_vectors = [bag_of_words(ticket["text"], vocab) for ticket in train_tickets]

    knn_9_predict = lambda text: predict_knn(
        text, train_tickets, vocab, train_vectors, k=9
    )

    mistakes = count_misses(knn_9_predict, test_tickets)
    print(f"k-NN (k=9) test mistakes: {mistakes} out of {len(test_tickets)}.")
