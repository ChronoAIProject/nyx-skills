"""Human-text output guard. Keep normal source links; reject tool artifacts.

Never run this on opaque IDs, revision tokens or machine permission evidence.
Reviewers/publishers reject a polluted source and request a new writer round;
they must not silently edit the canonical Doc or manufacture a clean snapshot.
"""
import re
from urllib.parse import urlsplit,unquote_plus
URL=re.compile(r'https?://[^\s<>]+')
MARKER=re.compile(r'(?:[\ue200-\ue203][^\n]*?[\ue201\ue203]|【[^】\n]*†[^】\n]*】|(?:cite)?turn\d+(?:view|search|fetch|file|image)\d+|\bcite\b)',re.I)


TRACKING={'fbclid','gclid','dclid','msclkid','igshid','mc_cid','mc_eid','_hsenc','_hsmi','vero_id'}


def clean_url(url):
    """Drop analytics keys only; retain raw business query bytes and fragments."""
    # Splitting/rejoining raw components avoids re-encoding signed URL values.
    suffix=''
    while url and (url[-1] in '.,;!?，。；！？' or (url[-1] in ')]' and url.count(url[-1])>url.count('(' if url[-1]==')' else '['))):
        suffix=url[-1]+suffix;url=url[:-1]
    base,mark,fragment=url.partition('#');path,querymark,query=base.partition('?')
    if not querymark:return url+suffix
    keep=[]
    for part in query.split('&'):
        key=unquote_plus(part.split('=',1)[0]).lower()
        if key.startswith('utm_') or key in TRACKING:continue
        keep.append(part)
    result=path+('?'+'&'.join(keep) if keep else '')
    return result+(mark+fragment if mark else '')+suffix


def sanitize_output(value,source_links=None):
    """Remove native/flattened citation artifacts and analytics deterministically.

    Only pass human text, never IDs or canonical manuscript readbacks. Missing
    marker URLs are removed, not invented. Required evidence is still checked
    separately; removing syntax is not proof of a factual claim.
    """
    links=source_links or {}
    def prose(text):
        def replace(m):
            found=links.get(m.group(0))
            return clean_url(found) if isinstance(found,str) and URL.fullmatch(found) else ''
        return MARKER.sub(replace,text)
    if isinstance(value,str):
        parts=[];start=0
        for match in URL.finditer(value):
            parts.extend((prose(value[start:match.start()]),clean_url(match.group(0))))
            start=match.end()
        parts.append(prose(value[start:]));return ''.join(parts)
    if isinstance(value,dict):return {k:sanitize_output(v,links) for k,v in value.items()}
    if isinstance(value,list):return [sanitize_output(v,links) for v in value]
    if isinstance(value,tuple):return tuple(sanitize_output(v,links) for v in value)
    return value


def require_plain(value):
    if not isinstance(value,str):raise ValueError('human text must be a string')
    if any(clean_url(m.group(0))!=m.group(0) for m in URL.finditer(value)):
        raise ValueError('tracking query parameter: clean before output')
    if MARKER.search(URL.sub('',value)):
        raise ValueError('tool citation artifact: rewrite human text using plain source links')
    return value


def human_values(value):
    """Validate text payloads recursively; callers select only human fields."""
    if isinstance(value,str):require_plain(value)
    elif isinstance(value,dict):
        for v in value.values():human_values(v)
    elif isinstance(value,(tuple,list)):
        for v in value:human_values(v)
    return value


ROLES=('scout','planner','writer','studio','fact-review','voice-review','reviewer','publisher','ledger')
CUSTOMER_ROLES=('front-desk','community-support')
ROOT_OUTPUT='最终回复与每次写入的人类文本先经sanitize_output硬清理，再require_plain校验：去掉原生/扁平工具引用标记，URL去utm_*等追踪参数；真实来源用普通链接，ID不改。按references/output-policy.md执行。'

def prepare_output(value, source_links):
    """Rewrite own human text using actual source URLs, then validate it.

    source_links maps an exact returned marker to its verified source URL.
    No fabricated URL, opaque-ID normalization or canonical-Doc repair.
    This offline helper is not a native platform interception layer.
    """
    def replace(match):
        marker=match.group(0)
        url=source_links.get(marker)
        if not isinstance(url,str) or URL.fullmatch(url) is None:
            raise ValueError('citation needs an actual plain source URL before output')
        return url
    if isinstance(value,str):
        # URLs are opaque source addresses. The checks inspect the surrounding
        # prose; a real URL path/query may itself contain the word cite.
        parts=[];start=0
        for url in URL.finditer(value):
            parts.extend((MARKER.sub(replace,value[start:url.start()]),url.group(0)))
            start=url.end()
        parts.append(MARKER.sub(replace,value[start:]))
        return require_plain(''.join(parts))
    if isinstance(value,dict):return {k:prepare_output(v,source_links) for k,v in value.items()}
    if isinstance(value,list):return [prepare_output(v,source_links) for v in value]
    if isinstance(value,tuple):return tuple(prepare_output(v,source_links) for v in value)
    return value


def plain_reply(role,text,source_links=None):
    """Same final-reply boundary for every full/lite employee role."""
    if role not in ROLES+CUSTOMER_ROLES:raise ValueError('unknown content role')
    return require_plain(sanitize_output(text,source_links))


def policy_markdown():
    return """# 所有岗位的统一输出与写入前检查

适用scout、planner、writer、studio、fact-review、voice-review、reviewer、publisher、ledger。回复全文（尤其末尾）、稿件、选题、来源、审稿结论/建议、媒体回执、事件、日报、发帖文字与文件名，在发送或每次写入之前都检查一遍；无活仍静默结束。

1. 检查完整待发文字或待写的人类文本字段，含工具返回后补到句尾的来源。拦截citeturn330617search0、citeturn732117view0以及cite、turn数字search/view/fetch/file/image数字、【…†…】与工具专用引用符号；相邻多个标记逐个处理，不能只检查正文而漏掉运行回复。
2. 最终回复和每次写入前，先sanitize_output再require_plain；确定性删去原生或扁平标记，包括多个紧连的citeturn数字view数字，多个相邻来源全部处理。能从原工具映射取到真实链接就替换为普通链接，不能取到就去掉标记，不编网址。必要来源仍缺失时记证据不足，不判通过。URL删除utm_*（包括utm_source=openai）、fbclid/gclid等追踪键，保留业务查询参数与fragment。自己的输出出现标记时，用该工具结果真实来源的普通https/http链接改写，再检查全文。多来源保留各自普通链接；不能编网址，也不能删掉必要证据。没有可核对来源时先查原结果，仍没有就不发送/写入含标记的文字，如实写证据不足，不声称核实通过。
3. 普通网址或文字来源可保留。opaque ID、modifiedTime、revisionId和机器权限证据原值复用，不做文字替换。审稿/发布若在写手原Doc中发现标记，退给写手新一轮修改；只改自己的结论/回复，不修改原Doc、不复制正文、不写快照。
4. 最后一步重新检查最终回复全文（包括最后一句）或本次写入全部人类文本字段，通过才发送/保存；任何后添文字都重新检查。此规则也适用于失败回复，不能把工具引用原样透传。

离线辅助：plain_reply(role,text,source_links)先确定性清理再校验九岗及front-desk/community-support最终回复；prepare_output用真实marker→URL映射改写自己的文本；require_plain/human_values拒绝遗留标记。原生工具环境按上述同一规则检查，Python辅助不是平台强制拦截器。Docs/Sheet/文件名的写前护栏继续拒绝未清理内容。
"""


def clean_write(tool,args,*,human_fields,role,call):
    """Explicit native-write boundary. Select text paths, never machine fields.

    The same call object is validated and sent, so a late appended suffix fails.
    An unlisted text field must be added to human_fields, not silently skipped.
    """
    from copy import deepcopy
    cleaned=deepcopy(args)
    for path in human_fields:
        node=cleaned
        for key in path[:-1]:node=node[key]
        node[path[-1]]=sanitize_output(node[path[-1]])
    if role in CUSTOMER_ROLES:
        for path in human_fields:
            value=cleaned
            for key in path:value=value[key]
            human_values(value)
    else:
        from content_limits import validate_call
        validate_call(role,tool,cleaned)
    return call(tool,cleaned)


if __name__=='__main__':
    # Pure stdin/stdout utility, no credentials/network. Tool-only workers follow
    # the literal transformations in output-policy; no native hook is implied.
    import sys,json
    print(json.dumps(sanitize_output(json.load(sys.stdin)),ensure_ascii=False))
