"""The few Buffer calls the queue needs: find the channel, upload a card, schedule a post.

API as documented at developers.buffer.com in December 2026: GraphQL at api.buffer.com, uploads (tus) at uploads.buffer.com,
one bearer key for both. The key needs the scopes posts:write, account:read, assets:read and assets:write.
The transport is passed in so the tests never touch the network.
"""
import base64, json, urllib.error, urllib.request

API, UPLOADS = "https://api.buffer.com", "https://uploads.buffer.com/uploads"


class BufferError(RuntimeError): pass


def http(method, url, headers, body):
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()


CREATE = """mutation Create($input: CreatePostInput!) { createPost(input: $input) {
  ... on PostActionSuccess { post { id dueAt status } }
  ... on MutationError { message } } }"""


class Buffer:
    def __init__(self, key, transport=http):
        if not key: raise BufferError("no Buffer API key")
        self.auth, self.send = {"Authorization": f"Bearer {key}"}, transport

    def gql(self, query, variables=None):
        st, body = self.send("POST", API, {**self.auth, "Content-Type": "application/json"}, json.dumps({"query": query, "variables": variables or {}}).encode())
        if st != 200: raise BufferError(f"Buffer answered {st}: {body[:200].decode('utf-8', 'replace')}")
        out = json.loads(body)
        if out.get("errors"): raise BufferError("; ".join(e.get("message", "") for e in out["errors"]))
        return out["data"]

    def channel(self, handle):
        """(organization id, channel id) of the X channel with this handle. Fails if it is missing, locked, disconnected or paused."""
        for org in self.gql("{ account { organizations { id } } }")["account"]["organizations"]:
            chans = self.gql("query C($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name service isLocked isDisconnected isQueuePaused } }", {"o": org["id"]})["channels"]
            for c in chans:
                if c["service"] == "twitter" and c["name"].lstrip("@").lower() == handle.lower():
                    bad = [k for k in ("isLocked", "isDisconnected", "isQueuePaused") if c.get(k)]
                    if bad: raise BufferError(f"channel @{handle} is not usable: {', '.join(bad)}")
                    return org["id"], c["id"]
        raise BufferError(f"no X channel @{handle} in this Buffer account")

    def upload(self, org, filename, data):
        meta = ",".join(f"{k} {base64.b64encode(v.encode()).decode()}" for k, v in (("filename", filename), ("organizationId", org)))
        st, body = self.send("POST", UPLOADS, {**self.auth, "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
                                               "Upload-Length": str(len(data)), "Upload-Metadata": meta}, data)
        if st not in (200, 201): raise BufferError(f"upload answered {st}: {body[:200].decode('utf-8', 'replace')}")
        asset = json.loads(body)
        if asset.get("status") != "ready": raise BufferError(f"upload not ready: {asset.get('status')}")
        return asset["id"]

    def schedule(self, channel, text, due_at, asset=None, alt=""):
        """One post at an exact time. Returns Buffer's post id. A refusal (queue full, bad input) raises; nothing is retried."""
        inp = {"channelId": channel, "text": text, "schedulingType": "automatic", "mode": "customScheduled", "dueAt": due_at,
               "assets": [{"image": {"id": asset, "metadata": {"altText": alt}}}] if asset else []}
        res = self.gql(CREATE, {"input": inp})["createPost"]
        if not res.get("post"): raise BufferError(res.get("message") or "Buffer refused the post")
        return res["post"]["id"]

    def draft(self, channel, texts, now=False):
        """A draft in Buffer for a person to review: one post, or a thread when there are several texts. Never scheduled.
        now=True publishes at once instead; only for a text a person has approved."""
        inp = {"channelId": channel, "text": texts[0], "schedulingType": "automatic", **({"mode": "shareNow"} if now else {"mode": "addToQueue", "saveToDraft": True})}
        if len(texts) > 1: inp["metadata"] = {"twitter": {"thread": [{"text": t} for t in texts]}}
        res = self.gql(CREATE, {"input": inp})["createPost"]
        if not res.get("post"): raise BufferError(res.get("message") or "Buffer refused the draft")
        return res["post"]["id"]

    def delete(self, post):
        res = self.gql("mutation D($input: DeletePostInput!) { deletePost(input: $input) { __typename ... on MutationError { message } } }", {"input": {"id": post}})["deletePost"]
        if res.get("message"): raise BufferError(res["message"])
