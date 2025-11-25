import pandas as pd
import matplotlib.pyplot as plt
from googleapiclient.discovery import build
from textblob import TextBlob
import os

#set up the youtube api KEY
api_key = 'AIzaSyCiEvWk9EGUPc5lIchkpZfPsmiS2pnu-2s'

#Youtube API client
youtube = build('youtube', 'v3', developerKey=api_key)

def fetch_comments(video_url):
    #extract the video id from the url
    video_id = video_url.split('v=')[1]   #split the url by 'v=' and get the second part

    comments = []
    #get comments from YT API
    result = youtube.commentThreads().list(
        part='snippet',                 #get the snippet of the comments
        videoId=video_id,           #video id
        textFormat="plainText",     #get comments in plain text
        maxResults=100      #get 100 comments
        ).execute()     #execute the request
    
    #store comments
    for item in result['items']:
        comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
        comments.append(comment)

    return comments

video_url = input("Enter the video URL: ")
comments = fetch_comments(video_url)
print(comments[:5])  # Display first 5 comments

#function to get the sentiment of the comments
def get_sentiment(comments):
    sentiment_results = []

    for comment in comments:
        analysis = TextBlob(comment).sentiment.polarity

        if analysis > 0:  # Check the polarity of the sentiment
            sentiment_results.append("Positive")
        elif analysis == 0:
            sentiment_results.append("Neutral")
        else:
            sentiment_results.append("Negative")
    
    return sentiment_results
    
#analyze the sentiment of the comments
sentiment_results = get_sentiment(comments)

# Create a DataFrame with the sentiment results
df = pd.DataFrame({'Sentiment': sentiment_results})

# Count the number of each sentiment
sentiment_counts = df['Sentiment'].value_counts()

import seaborn as sns

# ... (le reste du code précédent)

# Plot avec Seaborn
try:
    plt.figure(figsize=(8, 6))
    sns.barplot(x=sentiment_counts.index, y=sentiment_counts.values, 
               palette=['green', 'blue', 'red'])
    plt.title('Distribution des Sentiments des Commentaires')
    plt.xlabel('Sentiment')
    plt.ylabel('Nombre de Commentaires')
    
    # Ajouter les annotations
    for i, count in enumerate(sentiment_counts.values):
        plt.text(i, count + 0.5, str(count), ha='center')
    
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.show()
except Exception as e:
    print(f"Erreur lors de la création du graphique: {e}")
    print("Voici les données textuelles:")
    print(sentiment_counts)

