import json
import os



def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text




def parse_router_views(file_path,origin_vue_path):
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    analy_dict=json.loads(s=read_file_as_str(file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    data=[]
    for key in bindings:
        if bindings[key]=="data":
            data.append(key)
        if bindings[key]=="options":
            methods.append(key)
    froms=[]
    imports=[]
    routes_result=None
    routes_max_len=0
    for s in scripts:
        stype=s['type']
        if s['end']-s['start']>routes_max_len:
            routes_max_len=s['end']-s['start']
            routes_result=s
        if stype=="ImportDeclaration":
            imports.append(s['specifiers'][0]['local']['name'])
            froms.append(s['source']['extra']['rawValue'])
            
    arguments=routes_result['declaration']['arguments']
    routes=None
    for arg in arguments:
        properties=arg['properties']
        if properties[0]['key']['name']=="routes":
            routes=properties[0]['value']['elements']
    paths=[]
    components=[]
    for ro in routes:
        properties=ro['properties']
        for p in properties:
            if p['key']['name']=='path':
                paths.append(p['value']['value'])
            if p['key']['name']=='component':
                components.append(p['value']['name'])
            if p['key']['name']=='children':
                elements=p['value']['elements']
                father_p=paths[-1]
                for e in elements:
                    eproperties=e['properties']
                    for ep in eproperties:
                        if ep['key']['name']=='path':
                            paths.append(father_p+"/"+ep['value']['value'])
                        if ep['key']['name']=='component':
                            components.append(ep['value']['name'])
                    
    
    for p in range(len(paths)):
        ptemp=paths[p].split("/")
        presult=""
        i=0
        for pt in ptemp:
            if pt.find(":")!=-1:
                presult+="{"+str(i)+"}/"
                i+=1
            else:
                presult+=pt+"/"
        presult=presult[0:-1]
        paths[p]=presult

    for c in range(len(components)):
        if components[c].find("@")==-1:
            index=imports.index(components[c])
            components[c]=froms[index]
        else:
            atindex=components[c].find("@")
            colindex=components[c].find("'",atindex)
            components[c]=components[c][atindex:colindex]

    return paths,components
    
            
    

