import whisper, sys, json
m = whisper.load_model(sys.argv[2])
r = m.transcribe(sys.argv[1], language='de', word_timestamps=True, condition_on_previous_text=False, verbose=False)
off = float(sys.argv[4]) if len(sys.argv) > 4 else 0
json.dump(r, open(sys.argv[3], 'w'), ensure_ascii=False)
for s in r['segments']:
    print(f"{s['start']+off:7.1f}-{s['end']+off:7.1f} [{s['avg_logprob']:.2f}] {s['text'].strip()}")
