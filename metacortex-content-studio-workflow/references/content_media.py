"""Offline-testable media core intended to run inside NyxID chrono-sandbox.

An authorized transport must be supplied by a verified platform credential
bridge. This module neither implements that bridge nor receives model-visible
tokens. It does not provision services or perform live calls during validation.
"""
import base64
import hashlib
import json
import re
import struct
import zlib
from urllib.parse import urlparse


RUNTIME = 'chrono-sandbox-via-nyxid'
BLOCKED = 'blocked-platform-bug: NyxID#3104'
READINESS_CHECKS = (
    'platform-fix-deployed', 'sandbox-identity-and-connections',
    'sandbox-image-ocr-visual-verified', 'same-account-media-upload',
    'sheet-receipt-readback', 'independent-current-reviews',
    'real-illustrated-post-readback',
)


def readiness(evidence):
    """Only actual checks with stored evidence can release the deployment block."""
    if not isinstance(evidence, dict):return BLOCKED
    for key in READINESS_CHECKS:
        check=evidence.get(key)
        if not isinstance(check,dict) or check.get('passed') is not True:
            return BLOCKED
        if not isinstance(check.get('evidence'),str) or not check['evidence'].strip():
            return BLOCKED
    return 'ready'


def execute_request(script, approved_script_sha, job, dependencies=(), timeout_secs=120):
    """Build catalog POST /execute; job_digest is an opaque stable reference.

    Legacy optional *_sha business fields never require model-computed hashes.
    Only approved script and actual image bytes use programmatic SHA-256.
    """
    if not script or hashlib.sha256(script.encode()).hexdigest()!=approved_script_sha:
        raise ValueError('reviewed script hash mismatch')
    allowed={'job_id','work_id','revision','job_digest','mode','prompt','model','size',
             'asset','approved_sha','account','planned_at','budget_allowed','draft_event',
             'text_sha','sources_sha','policy_revision','prompt_sha',
             'content_fingerprint','input_fingerprint','source_snapshot','text_snapshot','image_brief','run_id','run_mode'}
    if not isinstance(job,dict) or set(job)-allowed:
        raise ValueError('business inputs only; credentials come from the verified runtime')
    if any(not job.get(k) for k in ('job_id','work_id','revision','job_digest')):
        raise ValueError('incomplete job identity')
    if any(not isinstance(v,(str,int,bool)) for v in job.values()):
        raise ValueError('business inputs must be scalar values')
    if type(timeout_secs) is not int or not 1<=timeout_secs<=120:
        raise ValueError('invalid execution timeout; also respect the live runtime limit')
    if not isinstance(dependencies,(tuple,list)) or any(not isinstance(d,str) or not d.strip() for d in dependencies):
        raise ValueError('reviewed dependency names required')
    return {'language':'python','script':script,'dependencies':list(dependencies),
            'env':{'CONTENT_JOB':json.dumps(job,ensure_ascii=False,sort_keys=True,allow_nan=False)},
            'network_enabled':True,'timeout_secs':timeout_secs,'output_type':'text'}


def execution_receipt(response, job_id, job_digest):
    """A 200, stdout alone, or success without the job binding is not a receipt."""
    if not isinstance(response,dict):raise ValueError('missing sandbox result')
    output=response.get('output')
    if not isinstance(output,dict):raise ValueError('missing structured sandbox output')
    if response.get('success') is not True or response.get('error') or type(output.get('exit_code')) is not int or output['exit_code']!=0:
        raise ValueError('sandbox execution did not complete')
    diagnostic=response.get('diagnostic_id')
    if not isinstance(diagnostic,str) or not diagnostic.strip():raise ValueError('missing sandbox diagnostic')
    stdout=output.get('stdout')
    if not isinstance(stdout,str) or len(stdout.encode())>8192:raise ValueError('short structured receipt required')
    try:receipt=json.loads(stdout)
    except (ValueError,TypeError) as exc:raise ValueError('invalid sandbox receipt') from exc
    fields={'job_id','work_id','revision','job_digest','asset','sha256','ocr','visual',
            'account','media_id','uploaded_at','expires_at','width','height','bytes'}
    if not isinstance(receipt,dict) or set(receipt)-fields:
        raise ValueError('receipt must contain only short business fields')
    if any(not isinstance(v,(str,int)) or isinstance(v,bool) or (isinstance(v,str) and len(v)>2048) for v in receipt.values()):
        raise ValueError('invalid receipt field')
    if receipt.get('job_id')!=job_id or receipt.get('job_digest')!=job_digest:
        raise ValueError('stale or unrelated sandbox result')
    if not receipt.get('work_id') or type(receipt.get('revision')) is not int or receipt['revision']<1:
        raise ValueError('missing receipt work identity')
    if receipt.get('ocr')!='ok' or receipt.get('visual')!='ok' or not receipt.get('asset') or not receipt.get('account'):
        raise ValueError('unverified image result')
    if not re.fullmatch(r'[0-9a-f]{64}',receipt.get('sha256','')) or not re.fullmatch(r'\d{1,30}',receipt.get('media_id','')):
        raise ValueError('missing image or media evidence')
    if type(receipt.get('expires_at')) is not int or type(receipt.get('uploaded_at')) is not int or receipt['expires_at']<=receipt['uploaded_at']+600:
        raise ValueError('missing or insufficient media expiry')
    return dict(receipt,runtime=RUNTIME,diagnostic_id=diagnostic)


def proxy_base(value):
    u=urlparse(value)
    if u.scheme!='https' or u.hostname != 'api.nyxid.ai' or u.query or u.fragment or u.username or u.port not in (None,443):
        raise ValueError('use an exact verified NyxID connection proxy')
    if not re.fullmatch(r'/api/v1/proxy/(?:s/)?[a-zA-Z0-9-]+/?',u.path):
        raise ValueError('invalid proxy path')
    return value.rstrip('/')+'/'


def png_info(data):
    if not isinstance(data,bytes) or not 64<=len(data)<=5*1024*1024 or data[:8]!=b'\x89PNG\r\n\x1a\n':
        raise ValueError('expected a complete PNG within image budget')
    offset=8;size=None;ended=False;has_data=False
    while offset<len(data):
        if offset+12>len(data):raise ValueError('truncated PNG')
        length=struct.unpack('>I',data[offset:offset+4])[0];kind=data[offset+4:offset+8]
        end=offset+12+length
        if end>len(data):raise ValueError('truncated PNG chunk')
        chunk=data[offset+8:offset+8+length]
        crc=struct.unpack('>I',data[offset+8+length:end])[0]
        if zlib.crc32(kind+chunk)&0xffffffff!=crc:raise ValueError('PNG checksum mismatch')
        if offset==8:
            if kind!=b'IHDR' or length!=13:raise ValueError('invalid image header')
            size=struct.unpack('>II',chunk[:8])
            if not all(64<=v<=8192 for v in size):raise ValueError('unsupported dimensions')
        if kind==b'IDAT':has_data=True
        if kind==b'IEND':
            if length or end!=len(data):raise ValueError('extra image bytes')
            ended=True
        offset=end
    if not ended or not has_data:raise ValueError('incomplete PNG')
    return {'width':size[0],'height':size[1],'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}


class SandboxMedia:
    def __init__(self, authorized_transport, image_proxy, media_proxy, account, quality_check):
        if not callable(authorized_transport):raise ValueError('verified runtime transport required')
        self.http=authorized_transport
        self.image_base=proxy_base(image_proxy);self.media_base=proxy_base(media_proxy)
        self.account=account;self.quality=quality_check
        if not account:raise ValueError('missing merchant account')
        if not callable(quality_check):raise ValueError('real pixel/OCR checks required before readiness')

    def request(self, method, base, path, body=None, content_type='application/json'):
        headers={'Content-Type':content_type,'User-Agent':'NyxIDSandboxContentMedia/1'}
        # The runtime transport attaches merchant-scoped authorization, enforces
        # endpoint/time limits, forbids redirects, and never logs credentials.
        return self.http(method,base+path,headers,body)

    def generate(self, prompt, model, size, budget_allowed):
        if budget_allowed is not True:raise ValueError('image spending not authorized')
        if not prompt or not model or not size:raise ValueError('missing verified image settings')
        body={'model':model,'prompt':prompt,'size':size,'n':1}
        response=self.request('POST',self.image_base,'images/generations',body)
        encoded=(response.get('data') or [{}])[0].get('b64_json')
        if not isinstance(encoded,str):raise ValueError('image response missing binary data')
        try:data=base64.b64decode(encoded,validate=True)
        except Exception as exc:raise ValueError('invalid image encoding') from exc
        info=png_info(data)
        verdict=self.quality(data)
        if not isinstance(verdict,dict) or verdict.get('ocr')!='ok' or verdict.get('visual')!='ok':
            raise ValueError('image not cleared by real OCR and visual checks')
        return data,dict(info,checks=verdict)

    def upload(self, image, approved_sha, asset_ref, now):
        info=png_info(image)
        if info['sha256']!=approved_sha or not asset_ref:raise ValueError('approved image bytes changed')
        me=self.request('GET',self.media_base,'users/me')
        if str((me.get('data') or {}).get('id'))!=self.account:raise ValueError('media connection account mismatch')
        init=self.request('POST',self.media_base,'media/upload/initialize',
                          {'media_type':'image/png','total_bytes':len(image),'media_category':'tweet_image'})
        media_id=str((init.get('data') or {}).get('id',''))
        if not re.fullmatch(r'\d{1,30}',media_id):raise ValueError('invalid media receipt')
        boundary='content-'+hashlib.sha256(image).hexdigest()[:20]
        body=(('--'+boundary+'\r\nContent-Disposition: form-data; name="segment_index"\r\n\r\n0\r\n--'+boundary+'\r\nContent-Disposition: form-data; name="media"; filename="image.png"\r\nContent-Type: image/png\r\n\r\n').encode()+image+('\r\n--'+boundary+'--\r\n').encode())
        self.request('POST',self.media_base,'media/upload/'+media_id+'/append',body,'multipart/form-data; boundary='+boundary)
        final=self.request('POST',self.media_base,'media/upload/'+media_id+'/finalize',b'')
        result=final.get('data') or {};processing=result.get('processing_info') or {}
        if processing and processing.get('state')!='succeeded':raise ValueError('media processing not complete')
        ttl=result.get('expires_after_secs')
        if type(ttl) is not int or ttl<=600:raise ValueError('missing or insufficient media expiry')
        return {'media_id':media_id,'account':self.account,'asset':asset_ref,'sha256':approved_sha,'uploaded_at':now,'expires_at':now+ttl}
