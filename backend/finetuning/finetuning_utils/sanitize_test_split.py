# Sanitize and split the dataset into train/validation/test sets
import json
import os

def remove_duplicate_responses():
    """
    Remove elements from clone_other_products.json if their response 
    is present in clone_evaluation.json responses.
    """
    # Load the evaluation dataset
    print("Loading evaluation_all_lg.json...")
    with open('evaluation_all_lg.json', 'r', encoding='utf-8') as f:
        evaluation_data = json.load(f)
    
    # Extract all responses from evaluation data for fast lookup
    evaluation_responses = set()
    for item in evaluation_data:
        if 'response' in item:
            evaluation_responses.add(item['response'])
    
    print(f"Found {len(evaluation_responses)} unique responses in evaluation dataset")
    
    # Load the other products dataset
    print("Loading train_all_lg.json...")
    with open('train_all_lg.json', 'r', encoding='utf-8') as f:
        other_products_data = json.load(f)

    print(f"Original train_all_lg.json has {len(other_products_data)} items")

    # Filter out items whose responses exist in evaluation dataset
    filtered_data = []
    duplicates_found = 0
    
    for item in other_products_data:
        if 'response' in item and item['response'] in evaluation_responses:
            duplicates_found += 1
        else:
            filtered_data.append(item)
    
    print(f"Found {duplicates_found} duplicate responses")
    print(f"Filtered dataset has {len(filtered_data)} items")
    
    # Create backup of original file
    backup_filename = 'all_lg_backup.json'
    if not os.path.exists(backup_filename):
        print(f"Creating backup: {backup_filename}")
        with open(backup_filename, 'w', encoding='utf-8') as f:
            json.dump(other_products_data, f, indent=2, ensure_ascii=False)
    
    # Save the filtered data
    print("Saving filtered train_all_lg.json...")
    with open('train_all_lg.json', 'w', encoding='utf-8') as f:
        json.dump(filtered_data, f, indent=2, ensure_ascii=False)
    
    print("✅ Sanitization complete!")
    print(f"   - Removed {duplicates_found} duplicate responses")
    print(f"   - Retained {len(filtered_data)} unique items")
    print(f"   - Original file backed up as {backup_filename}")

if __name__ == "__main__":
    remove_duplicate_responses()