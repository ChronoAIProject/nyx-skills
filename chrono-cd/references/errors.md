# Errors

Every error has the shape `{"error": "<key>", "error_code": <int>, "message": "<text>"}`.
Generic codes: `bad_request` 1000, `unauthorized` 1001, `forbidden`
1002, `not_found` 1003, `conflict` 1004, `internal_error` 1006, `validation_error` 1008.
chrono-cd codes:

| Key | Code | HTTP | Meaning |
|---|---|---|---|
| `app_not_found` | 13000 | 404 | The scope has no app by that name in that project. |
| `app_exists` | 13001 | 409 | A create collided with an existing app, or the app lives in another project. |
| `image_not_found` | 13002 | 400 | The registry has no manifest for the reference. |
| `image_unauthorized` | 13003 | 400 | Private package without a credential, or the credential was refused. |
| `registry_not_allowed` | 13004 | 400 | The image host is not one the platform pulls from (`ghcr.io`). |
| `registry_unavailable` | 13005 | 502 | The registry could not be reached. |
| `quota_exceeded` | 13006 | 409 | The app would exceed the owner's quota; the message says by how much. |
| `stale_generation` | 13007 | 409 | `If-Match` did not equal the stored generation. |
| `platform_unavailable` | 13008 | 503 | The platform did not answer; try again. |
| `addon_unavailable` | 13009 | 502 | The add-on provider failed. |
| `service_name_taken` | 13010 | 409 | Another app of the owner uses that service name. |
| `missing_secret_keys` | 13011 | 422 | The spec declares secret keys that are not set yet. The app is stored; set the secrets. |
| `reconcile_failed` | 13012 | 502 | The desired state was stored but could not be applied. Inspect `status` and retry. |
| `quota_request_pending` | 13013 | 409 | The owner already has a quota request awaiting a decision. |
| `telemetry_disabled` | 13014 | 501 | Metrics and logs are not available. |
| `telemetry_unavailable` | 13015 | 502 | Metrics and logs did not answer; try again. |
| `query_rejected` | 13016 | 400 | The query was not understood; the message says why. |
| `custom_domains_disabled` | 13020 | 501 | Custom domains are not available on this platform. |
| `rate_limited` | 13021 | 429 | Too many requests of one kind; the message says when to retry. |
| `redis_disabled` | 13022 | 501 | This deployment has the Redis add-on switched off; an app that declares `addons.redis` is refused and nothing is created. |
| `object_storage_disabled` | 13023 | 501 | This deployment has the object storage add-on switched off; an app that declares `addons.object_storage` is refused, and the object storage file routes answer this too. |
| `object_replace_disabled` | 13024 | 501 | Object replacement requires a configured Cloudflare purge token and zone. |
| `object_mp4_disabled` | 13027 | 501 | New signed and resumable MP4 uploads are disabled. Existing uploads can still complete. |

`conflict` (1004, 409) also answers a request that would add a MongoDB add-on when the
platform-wide capacity for them is used up. It is not the owner's quota and a quota
request does not change it; the message says to contact the platform team.
