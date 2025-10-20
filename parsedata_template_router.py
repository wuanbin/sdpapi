import json
import os




admin_flag=[]

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text


def get_child(childrens,depth):
    
    ctemp=childrens
    for d in depth:
        if d>=len(ctemp['children']):
            if len(depth)==1:
                return -2
            else:
                return -1
        else:
            ctemp=ctemp['children'][d]
    return ctemp
        

def get_last_child(childrens,depth):
    ctemp=childrens
    for d in depth:
        ctemp=ctemp['children'][d]
    return ctemp

def find_child_function(childrens):
    result=[]
    if 'props' in childrens:
        props=childrens['props']
        for p in props:
            if p['name']=='route':
                result.append(p['value']['content'])
    new_depth=[-1]
    while True:
        new_depth[-1]=new_depth[-1]+1
        cresult=get_child(childrens,new_depth)
        if cresult==-2:
            break
        elif cresult==-1:
            new_depth.pop(-1)
        else:
            if 'props' in cresult:
                props=cresult['props']
                for p in props:
                    if p['name']=='route':
                        result.append(p['value']['content'])
    return result


def analysis_script(origin_vue_path,script_file_path):
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    analy_dict=json.loads(s=read_file_as_str(script_file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    datas=[]
    apis=[]
    apiimportsource=dict()
    moduleimportsource=dict()
    for key in bindings:
        if bindings[key]=="data":
            datas.append(key)
        if bindings[key]=="options":
            methods.append(key)
    for s in scripts:
        stype=s['type']
        if stype=="ImportDeclaration":
            api=s['source']['value'][1:]
            if api.find("/api")!=-1:  
                apimoudle=s['specifiers'][0]['local']['name']
                apiimportsource[s['source']['value'][1:]]=apimoudle
            if api.find("/components")!=-1: 
                commoudle=s['specifiers'][0]['local']['name']
                moduleimportsource[s['source']['value'][1:]]=commoudle
    
    for key in apiimportsource:
        value=apiimportsource[key]
        start=0
        while True:
            oresult=origin_value.find(value+".",start)
            if oresult==-1:
                break
            oresult1=origin_value.find("(",oresult+len(value+"."))
            apis.append(origin_value[oresult:oresult1])
            start=oresult1
    components=[]
    for key in moduleimportsource:
        components.append(moduleimportsource[key])
    return (methods,datas,apis,components)


def parse_template_router(origin_vue_path,file_path,script_file_path):
    methods,datas,apis,components=analysis_script(origin_vue_path,script_file_path)

    analy_dict=json.loads(s=read_file_as_str(file_path))
    childrens=analy_dict
    depth=[-1]
    admin_routes=[]
    user_routes=[]
    while True:
        depth[-1]=depth[-1]+1
        cresult=get_child(childrens,depth)
        if cresult==-2:
            break
        elif cresult==-1:
            depth.pop(-1)
        else:
            if 'props' in cresult:
                props=cresult['props']
                a_flag=False
                for p in props:
                    if p['name']=='if':
                        aflag=False
                        for af in admin_flag:
                            if p['exp']['content'].replace(" ","").replace("\r","").replace("\n","").find(af)!=-1:
                                aflag=True
                        if aflag:
                            admin_routes+=find_child_function(cresult)
                        else:
                            user_routes+=find_child_function(cresult)
                    else:
                        user_routes+=find_child_function(cresult)
            last_child=get_last_child(childrens,depth)
            if 'children' in  last_child:
                depth.append(-1)


    admin_routes=list(set(admin_routes))
    user_routes=list(set(user_routes))
    for ae in admin_routes:
        user_routes.remove(ae)
    return [admin_routes,user_routes]
 
        
            
            
   

            
