# Access log summary

Analyze the Apache-style access log at `/app/access.log` and create the JSON report `/app/report.json`.

## Success criteria

1. `/app/report.json` exists and contains valid JSON whose top-level value is an object.
2. The object contains exactly these keys: `total_requests`, `unique_ips`, and `top_path`.
3. `total_requests` is an integer equal to the number of non-empty records in `/app/access.log`.
4. `unique_ips` is an integer equal to the number of distinct client IP addresses. The client IP is the first whitespace-delimited field of each record.
5. `top_path` is a non-empty string containing the request path that appears most often. Read the path from the quoted HTTP request field; the supplied log has one unique most-requested path.
6. Do not modify `/app/access.log`.
