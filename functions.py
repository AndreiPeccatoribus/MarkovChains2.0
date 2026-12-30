import random
import sqlite3
from constants import *

class MarkovMemory:
    def __init__(self, path="memory.db"):
        self.con = sqlite3.connect(path)
        self.con.execute("""CREATE TABLE IF NOT EXISTS bigrams (
            room  TEXT,
            word  TEXT,
            next  TEXT,
            count INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY (room, word, next))""")
        self.con.commit()
    
    def learn(self, room, corpus):
        corpus_lowered = corpus.lower()
        for elem in END_SYMBOLS:
            corpus_lowered = corpus_lowered.replace(elem, SEPARATOR)
        sentances = [f"{STRING_OPENING} {sentance} {STRING_ENDING}" for sentance in corpus_lowered.split(SEPARATOR)]
        for j in range (len(sentances)):
            phrase = sentances[j].split() # ну просто по пробелам наверное?
            if phrase != [STRING_OPENING, STRING_ENDING]:
                for i in range(len(phrase) - 1):
                    word = phrase[i]
                    n_word = phrase[i + 1]
                    string = "INSERT INTO bigrams(room, word, next) VALUES (?, ?, ?) ON CONFLICT(room, word, next) DO UPDATE SET count = count + 1"
                    self.con.execute(string, (room, word, n_word))
        self.con.commit()

    def generation(self, room):
        work_massive = [STRING_OPENING]
        while work_massive[-1] != STRING_ENDING:
            string = "SELECT next, count FROM bigrams WHERE room=? AND word=?"
            continuations = self.con.execute(string, (room, work_massive[-1])).fetchall()

            chosen_word = STRING_ENDING     # даже если ничего не выберется, будет конец строки
            words = []
            weights = []
            for wrd, cnt in continuations:
                words.append(wrd)
                weights.append(cnt)
            if words:
                chosen_word = random.choices(words, weights=weights)[0]
            work_massive.append(chosen_word)
        if len(work_massive) > 2:
            work_massive = work_massive[:-1]
            work_massive = work_massive[1::]
            work_massive[-1] += "."
            return " ".join(work_massive).capitalize()
        return "Ничего не придумалось."
