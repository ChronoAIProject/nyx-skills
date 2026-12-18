"""Render neutral Drive specs as requests; never connects or executes them."""
import argparse
import json
from pathlib import Path


def column_index(label):
    if not label or not label.isascii() or not label.isalpha() or label != label.upper():
        raise ValueError('column must contain uppercase ASCII letters')
    number = 0
    for char in label:
        number = number * 26 + ord(char) - ord('A') + 1
    return number - 1


def cell(value, bold=False):
    if value is None or value == '':
        result = {}
    elif isinstance(value, bool):
        result = {'userEnteredValue': {'boolValue': value}}
    elif isinstance(value, (int, float)):
        result = {'userEnteredValue': {'numberValue': value}}
    elif isinstance(value, str) and value.startswith('='):
        result = {'userEnteredValue': {'formulaValue': value}}
    else:
        result = {'userEnteredValue': {'stringValue': str(value)}}
    if bold:
        result['userEnteredFormat'] = {'textFormat': {'bold': True}}
    return result


def sheet_body(spec, timezone, name=None, include_data=True):
    sheets = []
    for index, tab in enumerate(spec['tabs']):
        rows = tab['rows']
        columns = max(26, max((len(row) for row in rows), default=0))
        metadata = [{} for _ in range(columns)]
        for label, width in tab.get('col_widths', {}).items():
            metadata[column_index(label)]['pixelSize'] = width
        for label in tab.get('hidden_cols', []):
            metadata[column_index(label)]['hiddenByUser'] = True
        props = {'sheetId': 1000 + index, 'title': tab['title'], 'index': index,
                 'gridProperties': {'frozenRowCount': tab.get('frozen_rows', 0),
                                    'rowCount': max(1000, len(rows)), 'columnCount': columns}}
        if tab.get('hidden'):
            props['hidden'] = True
        entry = {'properties': props, 'data': [{
            'startRow': 0, 'startColumn': 0,
            'rowData': [{'values': [cell(value, i == 0) for value in row]}
                        for i, row in enumerate(rows)], 'columnMetadata': metadata}]}
        if tab.get('protection'):
            entry['protectedRanges'] = [{'range': {'sheetId': 1000 + index},
                                        'description': tab['protection']['description'],
                                        'warningOnly': True}]
        if not include_data:entry['data']=[{'startRow':0,'startColumn':0,'columnMetadata':metadata}]
        sheets.append(entry)
    ids={tab['title']:1000+i for i,tab in enumerate(spec['tabs'])}
    named=[]
    definitions=spec.get('named_ranges',[]) or [dict(name=n,**r) for n,r in spec.get('namedRanges',{}).items()]
    for item in definitions:
        grid={k:v for k,v in item.items() if k not in ('name','tab')}
        grid['sheetId']=ids[item['tab']]
        named.append({'name':item['name'],'range':grid})
    return {'properties': {'title': name or spec['file_name'], 'timeZone': timezone,
                           'locale': 'zh_CN'}, 'sheets': sheets,'namedRanges':named}


def render(spec, parent, timezone, name=None):
    if not parent or not timezone:
        raise ValueError('parent and an owner-confirmed timezone are required')
    if spec['kind'] == 'doc':
        boundary = 'employee-doc-boundary'
        if boundary in spec['body']:
            raise ValueError('document contains multipart boundary')
        meta = json.dumps({'name': name or spec['file_name'],
                           'mimeType': 'application/vnd.google-apps.document',
                           'parents': [parent]}, ensure_ascii=False)
        body = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}'
                f'\r\n--{boundary}\r\nContent-Type: text/markdown; charset=UTF-8\r\n\r\n'
                f'{spec["body"]}\r\n--{boundary}--\r\n')
        if len(body.encode('utf-8'))>65536:raise ValueError('document request exceeds native64KiB')
        return [{'method': 'POST', 'path': '/upload/drive/v3/files?uploadType=multipart&fields=id',
                 'content_type': f'multipart/related; boundary={boundary}', 'body': body}]
    if spec['kind'] != 'sheet':
        raise ValueError('unsupported specification kind')
    # Native transport admits at most64KiB per body, with no percentage reserve.
    # Create grid/ranges first, then greedily pack actual typed row bytes. A row
    # is atomic; oversize rows fail rather than being silently truncated.
    def size(x):return len(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())
    initial=sheet_body(spec,timezone,name,include_data=False)
    if size(initial)>65536:raise ValueError('spreadsheet metadata exceeds native64KiB')
    requests=[{'method':'POST','path':'/v4/spreadsheets?fields=spreadsheetId',
               'body':initial,'save_response_as':'created'}]
    pending=[]
    def flush():
        if pending:
            requests.append({'method':'POST','path':'/v4/spreadsheets/<created.spreadsheetId>:batchUpdate','body':{'requests':list(pending)}});pending.clear()
    for i,tab in enumerate(spec['tabs']):
        for r,row in enumerate(tab['rows']):
            request={'updateCells':{'start':{'sheetId':1000+i,'rowIndex':r,'columnIndex':0},'rows':[{'values':[cell(v,r==0) for v in row]}],'fields':'userEnteredValue,userEnteredFormat.textFormat.bold'}}
            if size({'requests':[request]})>65536:raise ValueError('one spec row exceeds native64KiB')
            if size({'requests':pending+[request]})>65536:flush()
            pending.append(request)
    flush()
    requests.extend([
        {'method':'GET','path':'/drive/v3/files/<created.spreadsheetId>?fields=parents','save_response_as':'existing_parent'},
        {'method':'PATCH','path':'/drive/v3/files/<created.spreadsheetId>','query':{'addParents':parent,'removeParents':'<join(existing_parent.parents)>','fields':'id'},'body':{}}])
    return requests



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec', type=Path)
    parser.add_argument('parent')
    parser.add_argument('--tz', required=True, help='Owner-confirmed IANA timezone')
    parser.add_argument('--name')
    args = parser.parse_args()
    print(json.dumps({'execution': 'none', 'requests': render(
        json.loads(args.spec.read_text()), args.parent, args.tz, args.name)},
        ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
