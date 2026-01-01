import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from keras.preprocessing.sequence import pad_sequences  # Correct import

# Load data
data_dict = pickle.load(open('./data.pickle', 'rb'))

# Check for inconsistent lengths in the data
lengths = [len(sample) for sample in data_dict['data']]
print(set(lengths))  # Check if all lengths are the same

# Filter out invalid lists from both data and labels
filtered_data = []
filtered_labels = []

for sample, label in zip(data_dict['data'], data_dict['labels']):
    if len(sample) == 42:  # Ensure length matches
        filtered_data.append(sample)
        filtered_labels.append(label)

# Convert to numpy arrays after filtering
data = np.array(filtered_data)
labels = np.array(filtered_labels)

# Ensure correct shapes
print(f"Data shape: {data.shape}")  # Should print (number_of_samples, 42)
print(f"Labels shape: {labels.shape}")  # Should print (number_of_samples,)

# Split the data into training and testing sets
x_train, x_test, y_train, y_test = train_test_split(data, labels, test_size=0.2, shuffle=True, stratify=labels)

# Initialize and train the RandomForest model
model = RandomForestClassifier()
model.fit(x_train, y_train)

# Make predictions and evaluate the model
y_predict = model.predict(x_test)
score = accuracy_score(y_predict, y_test)

# Print accuracy score
print(f'{score * 100}% of samples were classified correctly!')

# Save the model
with open('model.p', 'wb') as f:
    pickle.dump({'model': model}, f)
