import asyncio
from twikit import Client, TooManyRequests
from datetime import datetime
from random import randint
import json


USERNAME = ''
EMAIL = ''
PASSWORD = ''

client = Client(language='en-US')

output = []
tweets = None
tweet_count = 0

async def login():
    await client.login(
        auth_info_1=USERNAME ,
        auth_info_2=EMAIL,
        password=PASSWORD
    )

async def get_tweet(tweets, query):
    if tweets is None:
        print(f'{datetime.now()} - Getting tweets...')
        tweets = await client.search_tweet(query, product='Top')
    else:
        wait_time = randint(5, 10)
        print(f'{datetime.now()} - Getting next tweets after {wait_time} seconds...')
        await asyncio.sleep(wait_time)
        tweets = await tweets.next()
    return tweets

async def main():
    global tweet_count, tweets

    await login()

    query = "indonesia" 
    while tweet_count < 10:
        try:
            tweets = await get_tweet(tweets, query)
        except TooManyRequests as e:
            rate_limit_reset = datetime.fromtimestamp(e.rate_limit_reset)
            print(f'{datetime.now()} - Rate limit reached. Waiting until {rate_limit_reset}')
            wait_time = (rate_limit_reset - datetime.now()).total_seconds()
            if wait_time > 0:
                await asyncio.sleep(wait_time)
            continue

        if not tweets:
            print(f'{datetime.now()} - No more tweets found')
            break

        for tweet in tweets:
            tweet_count += 1

            quote = None
            if tweet.quote:
                quote = {
                    'id': tweet.quote.id,
                    'username': tweet.quote.user.name,
                    'text': tweet.quote.text            
                }

            related_tweet = []
            if tweet.related_tweets:
                print("found related: ", len(tweet.related_tweets))
                for related in tweet.related_tweets:
                    related_tweet.append({
                        'id': related.id,
                        'username': related.user.name,
                        'text': related.text
                    })

            tweet_data = {'id': tweet.id, 
                          'username': tweet.user.name, 
                          'post': tweet.text, 
                          'hashtag': tweet.hashtags, 
                          'created_at': tweet.created_at, 
                          'possibly_sensitive': tweet.possibly_sensitive,
                          'reply_count': tweet.reply_count, 
                          'favorite_count': tweet.favorite_count, 
                          'view_count':tweet.view_count,
                          'retweet_count': tweet.retweet_count, 
                          'quote_count': tweet.quote_count, 
                          'quote': quote,
                          'related_tweet': related_tweet
                          }
            output.append(tweet_data)

        print(f'{datetime.now()} - Got {tweet_count} tweets')

    print(f'{datetime.now()} - Done! Got {tweet_count} tweets')

    print(json.dumps(output, indent=4))

if __name__ == "__main__":
    asyncio.run(main())