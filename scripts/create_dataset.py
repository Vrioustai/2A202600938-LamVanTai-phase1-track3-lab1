import json
import os

def main():
    with open('data/hotpot_mini.json', 'r', encoding='utf-8') as f:
        mini_data = json.load(f)
        
    examples = []
    # Duplicate the 8 examples 13 times to get 104 examples
    for i in range(13):
        for item in mini_data:
            new_item = item.copy()
            new_item['qid'] = f"{item['qid']}_{i}"
            examples.append(new_item)
            
    os.makedirs('data', exist_ok=True)
    out_path = 'data/hotpot_test_100.json'
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(examples, f, ensure_ascii=False, indent=2)
        
    print(f"Generated {len(examples)} examples (duplicated from mini set) to {out_path}")

if __name__ == "__main__":
    main()
