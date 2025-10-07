import re
import math
from collections import Counter, defaultdict

def read_stopwords(path):
    f = open(path, 'r', encoding='utf-8')
    stops = []
    for line in f:
        stops.append(line.strip())
    f.close()
    return set(stops)

def sanitize_text(txt):
    txt = re.sub(r'https?://\S+', '', txt)
    parts = re.findall(r'[\w]+|\s+', txt)
    txt = ''.join(parts)
    txt = txt.lower()
    txt = re.sub(r'\s+', ' ', txt).strip()
    return txt

def filter_stopwords(txt, stops):
    words = txt.split()
    filtered = []
    for w in words:
        if w not in stops:
            filtered.append(w)
    return ' '.join(filtered)

def stem_text(txt):
    words = txt.split()
    result = []
    for w in words:
        if w.endswith('ing'):
            neww = w[:-3]
            if neww:
                result.append(neww)
            else:
                result.append(w)
        elif w.endswith('ly'):
            neww = w[:-2]
            if neww:
                result.append(neww)
            else:
                result.append(w)
        elif w.endswith('ment'):
            neww = w[:-4]
            if neww:
                result.append(neww)
            else:
                result.append(w)
        else:
            result.append(w)
    return ' '.join(result)

def process_doc(path, stops):
    f = open(path, 'r', encoding='utf-8')
    content = f.read()
    f.close()
    stext = sanitize_text(content)
    ftext = filter_stopwords(stext, stops)
    final_text = stem_text(ftext)
    return final_text

def calc_tf(txt):
    words = txt.split()
    total = len(words)
    freq = Counter(words)
    tf_values = {}
    for word, count in freq.items():
        tf_values[word] = count / total
    return tf_values

def calc_idf(doc_texts):
    total_docs = len(doc_texts)
    doc_freq = defaultdict(int)
    for doc in doc_texts:
        seen = {}
        for word in doc.split():
            seen[word] = True
        for word in seen:
            doc_freq[word] += 1
    idf_values = {}
    for word, count in doc_freq.items():
        idf_values[word] = math.log(total_docs / count) + 1
    return idf_values

def calc_tfidf(tf_vals, idf_vals):
    tfidf = {}
    for word, tf_val in tf_vals.items():
        tfidf[word] = round(tf_val * idf_vals.get(word, 0), 2)
    return tfidf

def extract_top_words(tfidf_scores, top_n=5):
    items = list(tfidf_scores.items())
    items.sort(key=lambda x: (-x[1], x[0]))
    top = []
    counter = 0
    for item in items:
        if counter < top_n:
            top.append(item)
            counter += 1
        else:
            break
    return top

def main():
    doc_list = []
    f = open('tfidf_docs.txt', 'r', encoding='utf-8')
    for line in f:
        d = line.strip()
        if d:
            doc_list.append(d)
    f.close()
    
    stop_set = read_stopwords('stopwords.txt')
    processed_docs = []
    
    for doc in doc_list:
        proc_text = process_doc(doc, stop_set)
        out_f = open("preproc_" + doc, 'w', encoding='utf-8')
        out_f.write(proc_text)
        out_f.close()
        processed_docs.append(proc_text)
    
    idf_vals = calc_idf(processed_docs)
    
    for doc, text in zip(doc_list, processed_docs):
        tf_vals = calc_tf(text)
        tfidf_vals = calc_tfidf(tf_vals, idf_vals)
        top_words = extract_top_words(tfidf_vals, 5)
        out_file = open("tfidf_" + doc, 'w', encoding='utf-8')
        formatted = "[" + ", ".join("('{}', {})".format(word, score) for word, score in top_words) + "]"
        out_file.write(formatted)
        out_file.close()

if __name__ == "__main__":
    main()