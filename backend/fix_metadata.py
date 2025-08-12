import os
import re

# Get all model files
model_dir = "app/models"
files_to_fix = [
    "contract_group.py", "crm.py", "hr.py", "ifrs17.py", 
    "journal.py", "operations.py", "policy.py", "portfolio.py", 
    "product.py", "reinsurance.py"
]

for filename in files_to_fix:
    filepath = os.path.join(model_dir, filename)
    
    # Read file
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace metadata with meta_data
    content = content.replace('metadata = Column(JSON', 'meta_data = Column(JSON')
    
    # Write back
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fixed {filename}")

print("All files fixed!")