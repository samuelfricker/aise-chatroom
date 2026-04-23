from __future__ import annotations

import os
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')

ROOM_NAME = 'Global Chatroom'
PRESENCE_TTL_SECONDS = 30
MAX_NAME_LENGTH = 20
MAX_MESSAGE_LENGTH = 1000
POLL_INTERVAL_HINT_SECONDS = 3

store_lock = threading.Lock()
messages: list[dict[str, Any]] = []
participants: dict[str, dict[str, Any]] = {}
message_sequence = 0


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def now_ts() -> float:
    return time.time()


def ensure_client_id() -> str:
    client_id = session.get('client_id')
    if not client_id:
        client_id = str(uuid.uuid4())
        session['client_id'] = client_id
    return client_id


def cleanup_inactive_participants() -> None:
    cutoff = now_ts() - PRESENCE_TTL_SECONDS
    stale_ids = []
    for client_id, participant in participants.items():
        if participant['last_seen'] < cutoff:
            stale_ids.append(client_id)
    for client_id in stale_ids:
        participants.pop(client_id, None)


def current_participant() -> dict[str, Any] | None:
    client_id = ensure_client_id()
    with store_lock:
        cleanup_inactive_participants()
        participant = participants.get(client_id)
        if participant:
            participant['last_seen'] = now_ts()
        return participant.copy() if participant else None


def require_present_participant() -> tuple[dict[str, Any] | None, tuple[Any, int] | None]:
    client_id = ensure_client_id()
    with store_lock:
        cleanup_inactive_participants()
        participant = participants.get(client_id)
        if not participant:
            return None, (jsonify({'error': 'You are not in the chatroom.'}), 403)
        participant['last_seen'] = now_ts()
        return participant.copy(), None


def serialize_message(message: dict[str, Any]) -> dict[str, Any]:
    return {
        'id': message['id'],
        'author': message['author'],
        'text': message['text'],
        'created_at': message['created_at'],
    }


@app.get('/')
def index() -> str:
    ensure_client_id()
    return render_template(
        'index.html',
        room_name=ROOM_NAME,
        max_name_length=MAX_NAME_LENGTH,
        max_message_length=MAX_MESSAGE_LENGTH,
        poll_interval_hint_seconds=POLL_INTERVAL_HINT_SECONDS,
    )


@app.get('/api/state')
def get_state() -> tuple[Any, int] | Any:
    participant, error = require_present_participant()
    if error:
        return error

    with store_lock:
        cleanup_inactive_participants()
        payload = {
            'room_name': ROOM_NAME,
            'participant_name': participant['name'],
            'messages': [serialize_message(message) for message in messages],
            'participant_count': len(participants),
            'poll_interval_hint_seconds': POLL_INTERVAL_HINT_SECONDS,
        }
    return jsonify(payload)


@app.post('/api/join')
def join() -> tuple[Any, int]:
    data = request.get_json(silent=True) or {}
    name = str(data.get('name', '')).strip()

    if not name:
        return jsonify({'error': 'A name is required.'}), 400
    if len(name) > MAX_NAME_LENGTH:
        return jsonify({'error': f'Name must be at most {MAX_NAME_LENGTH} characters long.'}), 400

    client_id = ensure_client_id()
    with store_lock:
        cleanup_inactive_participants()
        participants[client_id] = {
            'name': name,
            'last_seen': now_ts(),
        }

    return jsonify({'message': 'Joined the chatroom.', 'name': name, 'room_name': ROOM_NAME}), 200


@app.post('/api/leave')
def leave() -> tuple[Any, int]:
    client_id = ensure_client_id()
    with store_lock:
        cleanup_inactive_participants()
        participants.pop(client_id, None)
    return jsonify({'message': 'Left the chatroom.'}), 200


@app.post('/api/messages')
def post_message() -> tuple[Any, int]:
    participant, error = require_present_participant()
    if error:
        return error

    data = request.get_json(silent=True) or {}
    text = str(data.get('text', '')).strip()

    if not text:
        return jsonify({'error': 'A message is required.'}), 400
    if len(text) > MAX_MESSAGE_LENGTH:
        return jsonify({'error': f'Message must be at most {MAX_MESSAGE_LENGTH} characters long.'}), 400

    global message_sequence
    with store_lock:
        message_sequence += 1
        message = {
            'id': message_sequence,
            'author': participant['name'],
            'text': text,
            'created_at': utc_now().isoformat(),
        }
        messages.append(message)

    return jsonify({'message': 'Message sent.', 'chat_message': serialize_message(message)}), 201


@app.get('/health')
def health() -> tuple[Any, int]:
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
