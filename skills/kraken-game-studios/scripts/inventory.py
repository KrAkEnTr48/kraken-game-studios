"""Read-only game project survey. Inspect path names only, never extract a ZIP."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile

SKIP = {'.git','.svn','.hg','.idea','.vs','.vscode','node_modules','__pycache__',
        '__macosx','.godot','temp','logs','obj','intermediate','deriveddatacache',
        'library','packagecache','.venv','venv','.cache'}
GROUPS = {
    "models": "blend fbx glb gltf obj dae usdz abc",
    "animations": "anim controller overridecontroller bvh",
    "scenes": "unity tscn scn umap rbxl rbxlx",
    "textures": "png jpg jpeg tga psd exr hdr dds webp ktx2",
    "materials": "mat material shader shadergraph hlsl glsl gdshader",
    "audio": "wav flac m4a ogg mp3 aiff bank",
    "video": "mp4 webm mov mkv avi",
    "code": "cs gd cpp h hpp js ts tsx lua luau py rs",
    "build_files": "exe apk aab ipa wasm pck pak"
}
EXT = {f'.{ext}':kind for kind,group in GROUPS.items() for ext in group.split()}
LIMIT = 80000

def entries(path, stats):
    if path.is_file():
        if path.suffix.lower() != '.zip':
            raise ValueError("Expected a project directory or ZIP")
        with zipfile.ZipFile(path) as z:
            for item in z.infolist():
                if item.is_dir():
                    continue
                mode = (item.external_attr >> 16) & 0o170000
                name = item.filename.replace('\\','/')
                if (name.startswith('/') or re.match('^[A-Za-z]:',name)
                    or '..' in name.split('/') or stat.S_ISLNK(mode)):
                    stats["unsafe_ignored"] += 1
                    continue
                parts = PurePosixPath(name).parts
                if parts and not any(part.lower() in SKIP for part in parts[:-1]):
                    yield parts
        return
    if not path.is_dir():
        raise ValueError("No such input")
    def error(_):
        stats["unreadable_dirs"] += 1
    for base,dirs,files in os.walk(path, followlinks=False, onerror=error):
        dirs[:]=sorted(s for s in dirs if s.lower() not in SKIP and not (Path(base)/s).is_symlink())
        rel=Path(base).relative_to(path).parts
        for file in sorted(files):
            p=Path(base)/file
            if not p.is_symlink() and p.is_file():
                yield (*rel,file)

def survey(path):
    stats=Counter(files=0,unsafe_ignored=0,unreadable_dirs=0)
    counts=Counter()
    roots=defaultdict(set)
    seen=set()
    limited=False
    scenes=[]
    for parts in entries(path,stats):
        if stats['files']>=LIMIT:
            limited=True
            break
        stats['files']+=1
        key='/'.join(parts).casefold()
        if key in seen:
            stats["duplicate_or_case_collisions"]+=1
        seen.add(key)
        leaf=parts[-1].lower()
        suffix=PurePosixPath(leaf).suffix
        if suffix in EXT:
            counts[EXT[suffix]]+=1
            if EXT[suffix]=='scenes' and len(scenes)<8:
                scenes.append('/'.join(parts))
        def mark(i,token):
            roots['/'.join(parts[:i]) or '.'].add(token)
        if leaf=='project.godot':mark(-1,'Godot')
        if suffix=='.uproject':mark(-1,'Unreal')
        if suffix in {'.rbxl','.rbxlx'}:mark(-1,'Roblox place')
        if leaf.endswith('.project.json'):mark(-1,'possible Rojo manifest')
        if leaf=='index.html':mark(-1,'web entry candidate')
        if leaf=='game.project':mark(-1,'Defold')
        if suffix=='.yyp':mark(-1,'GameMaker')
        if len(parts)>1 and parts[-2].lower()=='projectsettings' and leaf=='projectversion.txt':
            mark(-2,'ProjectSettings/ProjectVersion.txt')
        if len(parts)>1 and parts[-2].lower()=='packages' and leaf=='manifest.json':
            mark(-2,'Packages/manifest.json')
        for j,seg in enumerate(parts[:-1]):
            if seg.lower()=='assets' and (suffix in {'.unity','.meta','.asmdef','.prefab'} or leaf.endswith('.cs.meta')):
                mark(j,'Unity asset clues')
                break
    results=[]
    for root,marks in sorted(roots.items()):
        if 'ProjectSettings/ProjectVersion.txt' in marks:
            marks.add('Unity')
        elif 'Unity asset clues' in marks:
            marks.add('check for missing ProjectSettings')
        elif marks=={'Packages/manifest.json'}:
            continue
        results.append({"dir":root,"signals":sorted(marks)})
    return {"scope":"names only, excluding common caches and links",
            "scan":dict(stats),"file_limit_hit":limited,"counts":dict(sorted(counts.items())),
            "candidates":results[:40],"candidate_count":len(results),"scene_examples":scenes,
            "caution":"Manifests and assets are hints. Verify the entry point, version and runnable build separately."}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('path',type=Path)
    args=cli.parse_args()
    try:
        print(json.dumps(survey(args.path),indent=2,ensure_ascii=False))
    except (OSError,ValueError,zipfile.BadZipFile) as exc:
        cli.error(str(exc))
