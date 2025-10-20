import json
import os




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
    #print(depth)
    return ctemp
        

def get_last_child(childrens,depth):
    ctemp=childrens
    for d in depth:
        ctemp=ctemp['children'][d]
    return ctemp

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
    for key in bindings:
        if bindings[key]=="props":
            eprops.append(key)
        if bindings[key]=="data":
            datas.append(key)
        if bindings[key]=="options":
            methods.append(key)
    #print(methods)
    #print("________________")
    #print(data)
    #print("________________")
    for s in scripts:
        stype=s['type']
        if stype=="ImportDeclaration":
            api=s['source']['value'][1:]
            if api.find("/api")!=-1:  #如果是多个 换种方式处理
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
    #print(apis)
    return (methods,datas,apis,components,eprops)


def parse_data_to_component(file_path,script_file_path,origin_vue_path):
    methods,datas,apis,components,eprops=analysis_script(script_file_path,origin_vue_path)
    origin_value=read_file_as_str(origin_vue_path)
    origin_value=origin_value[origin_value.find("<script>"):]
    #print(methods,datas,apis,components)
    analy_dict=json.loads(s=read_file_as_str(file_path))
    childrens=analy_dict
    depth=[-1]
    sources=[]
    while True:
        depth[-1]=depth[-1]+1
        cresult=get_child(childrens,depth)
        if cresult==-2:
            break
        elif cresult==-1:
            depth.pop(-1)
        else:
            if 'tag' in cresult:
                #print(cresult['tag'])
                tag=cresult['tag']
                if tag in components:
                    props=cresult['props']
                    source=None
                    end=None
                    key_binds=[]
                    value_binds=[]
                    for p in props:
                        if p['name']=='for':
                            source=p['forParseResult']['source']['content']
                            end=p['forParseResult']['value']['content']
                            #print(source,end)
                            sources.append([tag,source])
                        if source is not None and p['name']=='bind':
                            key_binds.append(p['rawName'].replace(":",""))
                            value_binds.append(p['exp']['content'])
                        elif p['name']=='bind':
                            con=p['exp']['content']
                            c_flag=False
                            for d in datas:
                                if con.find(d)!=-1:
                                    c_flag=True
                                    break
                            if c_flag:
                                key_binds.append(p['rawName'].replace(":",""))
                                value_binds.append(p['exp']['content'])
                    if source is not None:
                        if source in datas:
                            pass
                            #print(tag,source,key_binds,value_binds)
                    else:
                        index1=-1
                        dtemp=None
                        for d in datas:
                            index2=origin_value.rfind(d)
                            if index2!=-1 and index2>index1:
                                index1=index2
                                dtemp=d
                        
                        sources.append([tag,dtemp])
                        #print(tag,key_binds,value_binds)
            last_child=get_last_child(childrens,depth)
            if 'children' in  last_child:
                depth.append(-1)
    return sources
            
        
        
            
            
   

            
    
if __name__ == "__main__":
    '''
    file_path="D:/论文/API Attack/20240330/vueparse/viewtemplate/searchBlogtemplate.json"
    script_file_path="D:/论文/API Attack/20240330/vueparse1/viewsoutput/searchBlogscript.txt"
    origin_vue_path="D:/论文/API Attack/20240330/vueparse1/views/searchBlog.vue"
    '''
    file_path="D:/论文/API Attack/20240330/vueparse/viewtemplate/components/myBlogListtemplate.json"
    script_file_path="D:/论文/API Attack/20240330/vueparse1/viewsoutput/components/myBlogListscript.txt"
    origin_vue_path="D:/论文/API Attack/20240330/vueparse1/components/myBlogList.vue"
    
    print(parse_data_to_component(file_path,script_file_path,origin_vue_path))
