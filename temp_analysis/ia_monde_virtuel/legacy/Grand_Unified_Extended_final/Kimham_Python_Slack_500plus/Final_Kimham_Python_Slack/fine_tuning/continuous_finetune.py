import time, json, os
METRICS='learning_pipeline/metrics_history.json'
SUGGEST='learning_pipeline/meta_suggestion.json'
os.makedirs('learning_pipeline',exist_ok=True)
def run():
    while True:
        # simplistic: write suggestion
        suggestion={'timestamp':time.time(),'target_marker':'','aggressiveness_delta':0.01}
        with open(SUGGEST,'w') as f: json.dump(suggestion,f)
        time.sleep(30)
if __name__=='__main__':
    run()
