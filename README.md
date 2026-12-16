# SMS spam check

1. Put your training CSV here as `spam.csv` (or set `SPAM_CSV=/path/to/file.csv`).
   It needs one column of `spam`/`ham` labels and one column of message text.
2. `pip install -r requirements.txt`
3. `python app.py`, then open http://127.0.0.1:5000

Create an account in the browser before checking messages. The API also needs a signed-in session.

See accounts and login times: `python view_users.py`. Do not share `users.db` or `secret.key`.

Accuracy on held-out data: `python model.py`
