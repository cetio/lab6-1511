"""
Program: Hacker News Top Stories (Lab 6, Option 1)
Author: Benjamin Johnston (bjohnston14)
Purpose: Fetch the top Hacker News stories and print their discussion links
         and comment counts, from most to fewest comments.
Starter code: Adapted from Eric Matthes's Python Crash Course, Third Edition,
              Chapter 17, hn_submissions.py, with Codex assistance.
              https://github.com/ehmatthes/pcc_3e/blob/main/chapter_17/hn_submissions.py
Date: 2026-12-16
"""

import sys
from html import unescape
from operator import itemgetter

import requests


API_URL = "https://hacker-news.firebaseio.com/v0"
STORY_LIMIT = 30
TIMEOUT = 10


def fetch_top_story_ids(session):
    """Return the first 30 IDs from the Hacker News top stories feed."""
    response = session.get(f"{API_URL}/topstories.json", timeout=TIMEOUT)
    print(f"Status code: {response.status_code}")
    response.raise_for_status()
    story_ids = response.json()

    if not isinstance(story_ids, list):
        raise ValueError("The API did not return a list of story IDs.")

    return story_ids[:STORY_LIMIT]


def fetch_stories(session, story_ids):
    """Collect story titles, discussion links, and comment counts."""
    stories = []
    for story_id in story_ids:
        item_url = f"{API_URL}/item/{story_id}.json"
        try:
            response = session.get(item_url, timeout=TIMEOUT)
            response.raise_for_status()
            story = response.json()
        except requests.RequestException as error:
            print(f"Could not load story {story_id}: {error}", file=sys.stderr)
            continue

        if not isinstance(story, dict):
            continue

        title = story.get("title")
        if not isinstance(title, str) or not title.strip():
            continue

        comment_count = story.get("descendants", 0)
        if type(comment_count) is not int or comment_count < 0:
            comment_count = 0

        stories.append({
            "title": unescape(title).strip(),
            "discussion": f"https://news.ycombinator.com/item?id={story_id}",
            "comments": comment_count,
        })

    return stories


def main():
    """Print the top stories in descending order by comment count."""
    with requests.Session() as session:
        try:
            story_ids = fetch_top_story_ids(session)
        except (requests.RequestException, ValueError) as error:
            print(f"Could not load top stories: {error}", file=sys.stderr)
            return 1

        stories = fetch_stories(session, story_ids)

    stories.sort(key=itemgetter("comments"), reverse=True)
    for story in stories:
        print(f"\nTitle: {story['title']}")
        print(f"Discussion link: {story['discussion']}")
        print(f"Comments: {story['comments']}")

    if not stories:
        print("No stories were available.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
