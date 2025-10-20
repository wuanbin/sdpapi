import json
import os




admin_flag=[]
user_flag=["==getStoreName()","getStoreName()=="]  
function=["@click","@close"]

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path,encoding='utf-8',errors = 'ignore').read()
    return all_the_text


#访问这个孩子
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


def is_argument_fun(x):
    return not (x.find("()")!=-1 or x.find("(")==-1)





def find_child_function(childrens):
    result=[]
    if 'props' in childrens:
        props=childrens['props']
        for p in props:
            if p['name']=='on' and 'rawName' in p and p['rawName'] in function:
                result.append(p['exp']['content'])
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
                    if p['name']=='on' and 'rawName' in p and p['rawName'] in function:
                        result.append(p['exp']['content'])
    return result


def analysis_script(script_file_path,origin_vue_path):
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    analy_dict=json.loads(s=read_file_as_str(script_file_path))
    bindings=analy_dict['bindings']
    scripts=analy_dict['scriptAst']
    methods=[]
    datas=[]
    apis=[]
    eprops=[]
    apiimportsource=dict()
    moduleimportsource=dict()
    #print(bindings)
    for key in bindings:
        if bindings[key]=="props":
            eprops.append(key)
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
    
    #print(importsource)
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
    #print(eprops)
    return (methods,datas,apis,components,eprops)

    

def parse_template_param_event(origin_vue_path,file_path,script_file_path):
    origin_value=read_file_as_str(origin_vue_path)
    methods,datas,apis,components,eprops=analysis_script(script_file_path,origin_vue_path)

    analy_dict=json.loads(s=read_file_as_str(file_path))
    childrens=analy_dict
    depth=[-1]
    admin_event=[]
    user_event=[]
    user_part_event=[]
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
                        uflag=False
                        #print(p['exp']['content'].replace(" ","").replace("\r","").replace("\n",""))
                        for af in admin_flag:
                            if p['exp']['content'].replace(" ","").replace("\r","").replace("\n","").find(af)!=-1:
                                aflag=True
                        for uf in user_flag:
                            if p['exp']['content'].replace(" ","").replace("\r","").replace("\n","").find(uf)!=-1:
                                uflag=True
                        
                        if aflag==True:
                            admin_event+=find_child_function(cresult)
                        if aflag==False and uflag==False:
                            user_event+=find_child_function(cresult)
                        if  uflag==True:
                            user_part_event+=find_child_function(cresult)
                    else:
                        user_event+=find_child_function(cresult)
            last_child=get_last_child(childrens,depth)
            if 'children' in  last_child:
                depth.append(-1)
    admin_event=list(set(admin_event))
    user_part_event=list(set(user_part_event))
    user_event=list(set(user_event))
    user_event=list(filter(is_argument_fun,user_event))
    user_event=list(filter(lambda f: f not in admin_event,user_event))
    user_event=list(filter(lambda f: f not in user_part_event,user_event))

    print("++++++++++++++++++++")
    
    admin_dict={}
    user_dict={}
    user_part_dict={}
    for ae in admin_event:
        index=origin_value.find(ae)
        dindex=-1
        ddata=None
        key=None
        if ae.find("(")==-1:
            key=ae
        else:
            key=ae[0:ae.find("(")]
        end=origin_value.find(key)
        dflag=False
        pflag=False
        fflag=False
        for d in datas:
            if origin_value.replace(" ","").find(d+":[]")==-1:
                continue
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                dflag=True
                fflag=True
        
        if fflag==False:
            for d in datas:
                if origin_value.replace(" ","").find(d+":")==-1: 
                    continue
                d_temp=origin_value.rfind(d,0,end)
                if d_temp>dindex:
                    dindex=d_temp
                    ddata=d
                    dflag=True
        
        for d in eprops:
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                pflag=True
                break
                
        if ddata is None:
            continue
        key=ae[0:ae.find("(")]
        
        if key not in admin_dict:
            admin_dict[key]=[ddata,dflag,pflag]
        else:
            if ddata not in admin_dict[key]:
                admin_dict[key].append([ddata,dflag,pflag])
    for ue in user_event:
        index=origin_value.find(ue)
        dindex=-1
        ddata=None
        key=None
        if ue.find("(")==-1:
            key=ue
        else:
            key=ue[0:ue.find("(")]
        end=origin_value.find(key)
        dflag=False
        pflag=False
        fflag=False
        for d in datas:
            if origin_value.replace(" ","").find(d+":[]")==-1: 
                continue
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                dflag=True
                fflag=True
                
        if fflag==False:
            for d in datas:
                if origin_value.replace(" ","").find(d+":''")==-1: 
                    continue
                d_temp=origin_value.rfind(d,0,end)
                if d_temp>dindex:
                    dindex=d_temp
                    ddata=d
                    dflag=True

                
        for d in eprops:
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                pflag=True
                break
        
        if ddata is None:
            continue
        if key not in user_dict:
            user_dict[key]=[ddata,dflag,pflag]
        else:
            if ddata not in user_dict[key]:
                user_dict[key].append([ddata,dflag,pflag])

    for ue in user_part_event:
        index=origin_value.find(ue)
        dindex=-1
        ddata=None
        key=None
        if ue.find("(")==-1:
            key=ue
        else:
            key=ue[0:ue.find("(")]
        end=origin_value.find(key)
        dflag=False
        pflag=False
        fflag=False
        for d in datas:
            if origin_value.replace(" ","").find(d+":[]")==-1:
                continue
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                fflag=True
        
        if fflag==False:
            for d in datas:
                if origin_value.replace(" ","").find(d+":")==-1: 
                    continue
                d_temp=origin_value.rfind(d,0,end)
                if d_temp>dindex:
                    dindex=d_temp
                    ddata=d
                    dflag=True
                
        for d in eprops:
            d_temp=origin_value.rfind(d,0,end)
            if d_temp>dindex:
                dindex=d_temp
                ddata=d
                pflag=True
                break
        
        if ddata is None:
            continue
        if key not in user_part_dict:
            user_part_dict[key]=[ddata,dflag,pflag]
        else:
            if ddata not in user_part_dict[key]:
                user_part_dict[key].append([ddata,dflag,pflag])
  

    return admin_dict,user_dict,user_part_dict
    
        
        
            
        

