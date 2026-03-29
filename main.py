import os
import random
from pathlib import Path

import praw
import requests

# Fill these in from https://www.reddit.com/prefs/apps
CLIENT_ID = "YOUR_CLIENT_ID"
CLIENT_SECRET = "YOUR_CLIENT_SECRET"
USERNAME = "YOUR_REDDIT_USERNAME"

USER_AGENT = f"python:memes.image.fetcher:v1.0 (by u/{USERNAME})"

SAVE_DIR = Path("downloaded_memes")
SAVE_DIR.mkdir(exist_ok=True)


def is_image_submission(submission) -> bool:
    """Return True if the Reddit submission looks like a direct image post."""
    url = getattr(submission, "url", "") or ""
    post_hint = getattr(submission, "post_hint", "") or ""

    image_exts = (".jpg", ".jpeg", ".png", ".webp")
    return (
        post_hint == "image"
        or url.lower().endswith(image_exts)
        or "i.redd.it" in url.lower()
    )


def download_image(url: str, out_dir: Path) -> Path:
    """Download an image URL to disk and return the saved path."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    filename = url.split("/")[-1].split("?")[0] or "meme.jpg"
    out_path = out_dir / filename

    with open(out_path, "wb") as f:
        f.write(response.content)

    return out_path


def main():
    reddit = praw.Reddit(
        client_id=CLIENT_ID,
        client_secret=CLIENT_SECRET,
        user_agent=USER_AGENT,
    )

    subreddit = reddit.subreddit("memes")

    # Pull a batch from hot posts and filter to images only
    candidates = [
        post for post in subreddit.hot(limit=50)
        if not post.stickied and is_image_submission(post)
    ]

    if not candidates:
        print("No image posts found.")
        return

    submission = random.choice(candidates)

    print(f"Title: {submission.title}")
    print(f"Author: u/{submission.author}")
    print(f"Score: {submission.score}")
    print(f"URL: {submission.url}")

    saved_path = download_image(submission.url, SAVE_DIR)
    print(f"Saved image to: {saved_path.resolve()}")


if __name__ == "__main__":
    main()
