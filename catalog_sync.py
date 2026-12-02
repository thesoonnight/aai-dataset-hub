import os, sqlite3, pwd,json
from pathlib import Path

def discover(db,root):
    folder=root/'data'
    known={r[0] for r in db.execute('SELECT path FROM datasets')}
    nested={p[len(str(folder))+1:].split('/')[0] for p in known if p.startswith(str(folder)+'/')}
    for p in folder.iterdir():
        if p.name in nested or p.name.startswith('.') or p.name.endswith(('.tmp','.part','.partial')) or p.is_symlink():
            continue
        try:
            if not (p.is_file() or p.is_dir()): continue
            uid=p.stat().st_uid
            str(p).encode()
        except (OSError,UnicodeError): continue
        try: owner=pwd.getpwuid(uid).pw_name
        except KeyError: owner=str(uid)
        name,sep,version=p.name.rpartition('@')
        if not name or not version: name,version=p.name,''
        with db:
            cur=db.execute("INSERT OR IGNORE INTO datasets(name,version,path,contact,kind,notes) VALUES(?,?,?,?,?,?)",
                (name,version,str(p),owner,'目录' if p.is_dir() else '文件','自动发现 · 传输完整性待确认'))
            if cur.rowcount:
                db.execute("INSERT INTO changes(actor,action,record,fields) VALUES(?,?,?,?)",
                    ('系统','自动发现',cur.lastrowid,str(p)))

def status(path):
    if path.startswith('s3://'): return '对象地址'
    try:
        if os.access(path,os.R_OK | (os.X_OK if os.path.isdir(path) else 0)): return '可访问'
    except OSError: pass
    return '路径失效或无权限'

def resolve(db,key):
    rows=[r for r in db.execute('SELECT id,name,version,path FROM datasets') if key in
          ('#'+str(r[0]),r[1],r[1]+'@'+r[2])]
    if len(rows)!=1:
        raise SystemExit('没有匹配记录' if not rows else '请用编号指定：\n'+'\n'.join('#%s %s %s %s'%tuple(r) for r in rows))
    path=rows[0][3]
    if status(path)=='路径失效或无权限': raise SystemExit('路径失效或无权限')
    print(path)
