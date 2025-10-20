import os
import json
from parse_front import get_components_info
from parse_front import get_views_info
from parse_front import routers
from parse_front import get_back_result
from parse_backend import get_table_for_key
from parse_backend import get_table_relation_key
from parse_front import get_post_front
from union_sql import union_all
from parse_backend_result import parse_result
from parse_script_router_component import parse_router_views

sdp_file="sdp.txt"
backend_result_file= 'backend_result.txt'
router_file_path="/viewsoutput/router/routerscript.txt"
router_origin_vue_path="/router/router.js"


def find_occurrences(text, pattern):
    occurrences = []
    start = 0
    while True:
        index = text.find(pattern, start)
        if index == -1:
            break
        occurrences.append(index)
        start = index + 1
    return occurrences


def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + ' does not exist')
    all_the_text = open(file_path,encoding='utf-8').read()
    return all_the_text


def write_file(content):
    with open(sdp_file, 'w') as f:
        f.write(content)


def get_resource_type(resource):
    result=None
    resource_type={"announcement":"B",
                   "blog":"A",
                   "code":"B",
                   "discuss":"A",
                   "message":"A",
                   "reply":"A",
                   "tag":"A",
                   "user":"C",
                   "userlike":"A",
                   "role":"A"
        }
    if resource in resource_type:
        result=resource_type[resource]
    return  result


def papi_foreign_to_capi(papi,capi,components_info,views_info):
    ckey=None
    pkey=None
    for key in views_info:
        view=views_info[key]
        apis=view["api"]
        for a in range(len(apis)):
            if apis[a].find(capi)!=-1:
                ckey=view['api_info'][a][1][0]
            if apis[a].find(papi)!=-1:
                pkey=view['api_info'][a][1]
    if ckey is not None and pkey is not None:
        pkey=pkey.replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
        
            
                

def parse_components(result_file):
    result = read_file_as_str(result_file).split('\n')
    i = 0
    components={}
    

    while i < len(result):
        r = result[i]
        if r.find("components:")!=-1:
            components_papi_capi={}
            components_papi_router={}
            components_papi_template={}
            components_views_router=[]
            components_views_consumer=[]
            key=r.replace(" ","").split(":")[1].split(".")[0]
            temp = []
            j = i + 1
            while j < len(result) and result[j].find('components:') == -1:
                j += 1
            for k in range(i+1, j):
                temp.append(result[k])
            papi_capi=temp[1].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            components_views_router=temp[3].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            papi_router=temp[5].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            papi_template=temp[7].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            components_views_consumer=temp[9].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            if "" in papi_capi:
                papi_capi.remove("")
            if "" in components_views_router:
                components_views_router.remove("")
            if "" in papi_router:
                papi_router.remove("")
            if "" in papi_template:
                papi_template.remove("")
            if "" in components_views_consumer:
                components_views_consumer.remove("")

            for k in range(0,len(papi_capi),2):
                p=papi_capi[k]
                c=papi_capi[k+1]
                if p in components_papi_capi:
                    components_papi_capi[p].append(c)
                else:
                    components_papi_capi[p]=[c]
                  
            for k in range(0,len(papi_router),2):
                p=papi_router[k]
                r=papi_router[k+1]
                if p in components_papi_router:
                    components_papi_router[p].append(r)
                else:
                    components_papi_router[p]=[r]
                
            for k in range(0,len(papi_template),2):
                p=papi_template[k]
                t=papi_template[k+1]
                if p in components_papi_template:
                    components_papi_template[p].append(t)
                else:
                    components_papi_template[p]=[t]
            i=j
            components[key]={"components_papi_capi":components_papi_capi,
                             "components_papi_router":components_papi_router,
                             "components_papi_template":components_papi_template,
                             "components_views_router":components_views_router,
                             "components_views_consumer":components_views_consumer}
        else:
            i=i+1
    return components
        

def parse_views(result_file):
    result = read_file_as_str(result_file).split('\n')
    i = 0
    views={}
    
    
    while i < len(result):
        r = result[i]
        if r.find("views:")!=-1:
            views_papi_capi={}
            views_papi_router={}
            views_papi_template={}
            views_router_capi=[]
            key=r.replace(" ","").split(":")[1].split(".")[0]
            #print(key)
            temp = []
            j = i + 1
            while j < len(result) and result[j].find('views:') == -1:
                j += 1
            for k in range(i+1, j):
                temp.append(result[k])
            papi_capi=temp[1].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            views_router_capi=temp[3].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            papi_router=temp[5].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            papi_template=temp[7].replace(" ","").replace("[","").replace("]","").replace("'","").split(",")
            if "" in papi_capi:
                papi_capi.remove("")
            if "" in views_router_capi:
                views_router_capi.remove("")
            if "" in papi_router:
                papi_router.remove("")
            if "" in papi_template:
                papi_template.remove("")
            for k in range(0,len(papi_capi),2):
                p=papi_capi[k]
                c=papi_capi[k+1]
                if p in views_papi_capi:
                    views_papi_capi[p].append(c)
                else:
                    views_papi_capi[p]=[c]
                    
            for k in range(0,len(papi_router),2):
                p=papi_router[k]
                r=papi_router[k+1]
                if p in views_papi_router:
                    views_papi_router[p].append(r)
                else:
                    views_papi_router[p]=[r]
                
            for k in range(0,len(papi_template),2):
                p=papi_template[k]
                t=papi_template[k+1]
                if p in views_papi_template:
                    views_papi_template[p].append(t)
                else:
                    views_papi_template[p]=[t]
            i=j
            views[key]={"views_papi_capi":views_papi_capi,
                             "views_papi_router":views_papi_router,
                             "views_papi_template":views_papi_template,
                             "views_router_capi":views_router_capi}
        else:
            i=i+1
    return views

def find_component_router_view(component_info,component,method):
    paths,components=routers()
    for ci in component_info:
        if ci.find(component)!=-1:
            router=component_info[ci]['router']
            for r in range(len(router)):
                if router[r]==method:
                     rtemp=router[r+1].replace("'","").split("/")
                     start=0
                     for rt in range(len(rtemp)):
                         if rtemp[rt].find("+")!=-1:
                             rtemp[rt]="{"+str(start)+"}"
                             start=start+1
                     frouter='/'.join(rtemp)
                     for r in range(len(paths)):
                         if paths[r]==frouter:
                             if frouter.find("{0}")==-1:
                                 return None
                             return components[r].split('/')[-1]

def find_views_router_view(view_info,view,method):
    paths,components=routers()
    for vi in view_info:
        if cvi.find(view)!=-1:
            router=view_info[vi]['script_router']
            for r in range(len(router)):
                if router[r]==method:
                     rtemp=router[r+1].replace("'","").split("/")
                     start=0
                     for rt in range(len(rtemp)):
                         if rtemp[rt].find("+")!=-1:
                             rtemp[rt]="{"+str(start)+"}"
                             start=start+1
                     frouter='/'.join(rtemp)
                     for r in range(len(paths)):
                         if paths[r]==frouter:
                             if frouter.find("{0}")==-1:
                                 return None
                             return components[r].split('/')[-1]                         
                     
                     

def find_sql(views_info,fapi,table,column):
    for key in views_info:
        view=key
        api=views_info[key]["api"]
        #print(api)
        for a in range(len(api)):
            ap=api[a]
            if ap==fapi or ap.split(".")[-1]==fapi:
                #print(a)
                #print(views_info[key])
                api_info=views_info[key]["api_info"]
                for ai in range(len(api_info)):
                    api_in=api_info[ai][0]
                    for aii in range(len(api_in)):
                        api_i=api_in[aii]

                        strapi_i=str(api_i).replace(" ","").replace("[","").replace("]","").replace("'","")
                        
                        if strapi_i.find(table+","+column)!=-1:
                            return views_info[key]["api_sql"][aii]

def find_sql_comp(component_info,fapi,table,column):
    for key in component_info:
        view=key
        api=component_info[key]["api"]
        

        for a in range(len(api)):
            ap=api[a]
            if ap==fapi or ap.split(".")[-1]==fapi or ap.split(".")[-1]==fapi.split(".")[-1]:

                api_info=component_info[key]["api_info"]
                for ai in range(len(api_info)):
                    api_in=api_info[ai][0]
                    for aii in range(len(api_in)):
                        api_i=api_in[aii]
 
                        strapi_i=str(api_i).replace(" ","").replace("[","").replace("]","").replace("'","")
                        
                        if strapi_i.find(table+","+column)!=-1:
                            return component_info[key]["api_sql"][aii]


                        
def get_father_table_column(views_info,component_info,papi_to_capi,fapi):
    for key in papi_to_capi:
        capis=papi_to_capi[key]
        for capi in capis:
            if not (capi==fapi or capi.split(".")[-1]==fapi or capi.split(".")[-1]==fapi.split(".")[-1]):
                continue
            for key1 in views_info:
                view=key1
                api=views_info[key1]["api"]
                for a in range(len(api)):
                    ap=api[a]
                    if ap==capi or ap.split(".")[-1]==capi or capi.split(",")[-1]==ap.split(",")[-1]:
                        ctablescolumn=views_info[key1]["api_info"][a][1]
                        for ctc in ctablescolumn:
                            result1=find_sql(views_info,key,ctc[0],ctc[1])
                            if result1 is not None:
                                return result1
                            result2=find_sql_comp(component_info,key,ctc[0],ctc[1])
                            if result2 is not None:
                                return result2


def get_father_table_column_comp(views_info,component_info,papi_to_capi,fapi):
    for key in papi_to_capi:
        capis=papi_to_capi[key]
        for capi in capis:
            if not (capi==fapi or capi.split(".")[-1]==fapi or capi.split(".")[-1]==fapi.split(".")[-1] ):
                continue
            for key1 in component_info:
                view=key1
                api=component_info[key1]["api"]
                for a in range(len(api)):
                    ap=api[a]
                    if ap==capi or ap.split(".")[-1]==capi or capi.split(",")[-1]==ap.split(",")[-1]:
                        ctablescolumn=component_info[key1]["api_info"][a][1]
                        for ctc in ctablescolumn:
                            result1=find_sql(views_info,key,ctc[0],ctc[1])
                            if result1 is not None:
                                return result1
                            result2=find_sql_comp(component_info,key,ctc[0],ctc[1])
                            if result2 is not None:
                                return result2

def find_backend_api(views_info,component_info,p_papi):
    bpapi=None
    for key in views_info:
        page_api=views_info[key]["api"]
        backend_api=views_info[key]["api_map"]
        for pi in range(len(page_api)):
            if page_api[pi].split(".")[-1]==p_papi:
                bpapi=backend_api[pi]
                break
    if bpapi is None:
        for key in component_info:
            page_api=component_info[key]["api"]
            backend_api=component_info[key]["api_map"]
            for pi in range(len(page_api)):
                if page_api[pi].split(".")[-1]==p_papi:
                    bpapi=backend_api[pi]
                    break
    return bpapi

def find_path_view(router_detail,path):
    path_router=router_detail[0]
    view_router=router_detail[1]
    for pr in range(len(path_router)):
        if path_router[pr]==path:
            return view_router[pr].split("/")[-1]+".vue"
    return None

def find_resource_insert_neighbour(views_info,resource,view,router_detail,backend_result):
    result=[]
    api_result=[]
    for key in views_info:
        if key==view:
            script_router=views_info[key]["script_router"]
            template_router=views_info[key]["template_router"][1]
            component_script_router=views_info[key]["component_script_router"]
            component_template_router=views_info[key]["component_template_router"]
            for sc in script_router:
                view=find_path_view(router_detail,sc)
                if view is None:
                    continue
                api=views_info[view]["api"]
                api_map=views_info[view]["api_map"]
                for ami in range(len(api_map)):
                    am=api_map[ami]
                    if am not in backend_result:
                        continue
                    insert_list=list(backend_result[am]["INSERT"])
                    for insert in insert_list:
                        insert_resource=insert.split(",")[0]
                        if insert_resource==resource:
                            result=list(set(result+[insert]))
                            api_result=list(set(api_result+[api[ami]]))
            for sc in template_router:
                view=find_path_view(router_detail,sc)
                if view is None:
                    continue
                api=views_info[view]["api"]
                api_map=views_info[view]["api_map"]
                for ami in range(len(api_map)):
                    am=api_map[ami]
                    if am not in backend_result:
                        continue
                    insert_list=list(backend_result[am]["INSERT"])
                    for insert in insert_list:
                        insert_resource=insert.split(",")[0]
                        if insert_resource==resource:
                            result=list(set(result+[insert]))
                            api_result=list(set(api_result+[api[ami]]))
            for sc in component_script_router:
                view=find_path_view(router_detail,sc)
                if view is None:
                    continue
                api=views_info[view]["api"]
                api_map=views_info[view]["api_map"]
                for ami in range(len(api_map)):
                    am=api_map[ami]
                    if am not in backend_result:
                        continue
                    insert_list=list(backend_result[am]["INSERT"])
                    for insert in insert_list:
                        insert_resource=insert.split(",")[0]
                        if insert_resource==resource:
                            result=list(set(result+[insert]))
                            api_result=list(set(api_result+[api[ami]]))
            for sc in component_template_router:
                view=find_path_view(router_detail,sc)
                if view is None:
                    continue
                api=views_info[view]["api"]
                api_map=views_info[view]["api_map"]
                for ami in range(len(api_map)):
                    am=api_map[ami]
                    if am not in backend_result:
                        continue
                    insert_list=list(backend_result[am]["INSERT"])
                    for insert in insert_list:
                        insert_resource=insert.split(",")[0]
                        if insert_resource==resource:
                            result=list(set(result+[insert]))
                            api_result=list(set(api_result+[api[ami]]))
    return result,api_result
                    

def find_backend_api_info(views_info,view_api_name,backend_result):
    for view in views_info:
        api=views_info[view]["api"]
        api_map=views_info[view]["api_map"]
        for a in range(len(api)):
            if api[a].split(".")[-1]==view_api_name.split(".")[-1]:
                b_path=api_map[a]
                insert=backend_result[b_path]["INSERT"]
                update=backend_result[b_path]["UPDATE"]
                delete=backend_result[b_path]["DELETE"]
                select=backend_result[b_path]["SELECT"]
                return (select,delete,insert,update)
    return None
            


def sdp(result_file):
    if os.path.exists(sdp_file):
        os.remove(sdp_file)
    components=parse_components(result_file)
    views=parse_views(result_file)
   
    component_info=get_components_info()
    views_info=get_views_info()
    papi_to_capi={}
    srouters=routers()

    for key in components:
        c=components[key]
        if len(c['components_views_router'])!=0:
            new_cvr=[]
            for key1 in component_info:
                if key+'.vue' in key1:
                    new_cvr=component_info[key1]['router'][1:len(component_info[key1]['router']):2]
                    for k in range(len(new_cvr)):
                        rtemp=new_cvr[k].replace("'","").split("/")
                        start=0
                        for rt in range(len(rtemp)):
                            if rtemp[rt].find("+")!=-1:
                                rtemp[rt]="{"+str(start)+"}"
                                start=start+1
                        frouter='/'.join(rtemp)
                        for j in range(len(srouters[0])):
                            if srouters[0][j]==frouter:
                                new_cvr[k]=srouters[1][j]
                    c['components_views_router']=new_cvr
                    break
                        
                

    print("component_info")
    print(component_info)
    print("             ")
    print("             ")
    print("             ")

   

   
    for key in components:
        c=components[key]
        if len(c['components_papi_router'].keys())!=0:
            for cpr in c['components_papi_router']:
                papi=cpr
                router_views=c['components_papi_router'][papi]
                for rc in router_views:
                    component=key+".vue"
                    frv=find_component_router_view(component_info,component,rc)
                    if frv is None:
                        continue
                    findviewvrc=views[frv]["views_router_capi"]
                    if papi in c["components_papi_capi"]:
                        c["components_papi_capi"][papi]=list(set(c["components_papi_capi"][papi]+findviewvrc))
                    else:
                        c["components_papi_capi"][papi]=list(set(findviewvrc))
                              
        if len(c['components_papi_template'].keys())!=0:
            for cpt in c['components_papi_template']:
                papi=cpt
                compo_compos=c['components_papi_template'][cpt]
                for cc in compo_compos:
                    cc_next=components[cc]
                    cvr=cc_next['components_views_router']
                    cvc=cc_next['components_views_consumer']
                    if papi in c['components_papi_router']:
                        c['components_papi_router'][papi]=list(set(c['components_papi_router'][papi]+cvr))
                    else:
                        c['components_papi_router'][papi]=cvr
                    if papi in c['components_papi_capi']:
                        c['components_papi_capi'][papi]=list(set(c['components_papi_capi'][papi]+cvc))
                    else:
                        c['components_papi_capi'][papi]=cvc
    

        
    for key in components:
        c=components[key]
        if len(c['components_papi_router'].keys())!=0:
            for cpr in c['components_papi_router']:
                papi=cpr
                capi=None
                router_views=c['components_papi_router'][papi]
                for rc in router_views:
                    find_view=rc.split("/")[-1]
                    for key1 in views:
                        if key1==find_view:
                            capi=views[key1]['views_router_capi']
                if capi is not None:
                    if c['components_papi_capi'][papi] is None:
                        c['components_papi_capi'][papi]=capi
                    else:
                        c['components_papi_capi'][papi]=list(set(c['components_papi_capi'][papi]+capi))
    
    
                            
            
    print("components")
    print(components)
    print("             ")
    print("             ")
    print("             ")

    
    for key in views:
        v=views[key]
        if len(v['views_papi_router'].keys())!=0:
            for vpr in v['views_papi_router']:
                papi=vpr
                router_views=c['views_papi_router'][papi]
                for rc in router_views:
                    view=key+".vue"
                    frv=find_view_router_view(views_info,view,rc)
                    if frv is None:
                        continue
                    findviewvrc=views[frv]["views_router_capi"]
                    if papi in v["views_papi_capi"]:
                        c["views_papi_capi"][papi]=list(set(c["views_papi_capi"][papi]+findviewvrc))
                    else:
                        c["views_papi_capi"][papi]=list(set(findviewvrc))
            
        
        if len(v['views_papi_template'].keys())!=0:
            for vpt in v['views_papi_template']:
                papi=vpt
                views_compos=v['views_papi_template'][vpt]
                for vc in views_compos:
                    vc_next=components[vc]
                    cvr=vc_next['components_views_router']
                    cvc=vc_next['components_views_consumer']
                    if papi in v['views_papi_router']:
                        v['views_papi_router'][papi]=list(set(v['views_papi_router'][papi]+cvr))
                    else:
                        v['views_papi_router'][papi]=cvr
                    if papi in v['views_papi_capi']:
                        v['views_papi_capi'][papi]=list(set(v['views_papi_capi'][papi]+cvc))
                    else:
                        v['views_papi_capi'][papi]=cvc


    for key in views:
        c=views[key]
        if len(c['views_papi_router'].keys())!=0:
            for cpr in c['views_papi_router']:
                papi=cpr
                capi=None
                router_views=c['views_papi_router'][papi]
                for rc in router_views:
                    find_view=rc.split("/")[-1]
                    for key1 in views:
                        if key1==find_view:
                            capi=views[key1]['views_router_capi']
                if capi is not None:
                    if c['views_papi_capi'][papi] is None:
                        c['views_papi_capi'][papi]=capi
                    else:
                        c['views_papi_capi'][papi]=list(set(c['views_papi_capi'][papi]+capi))

    for key in views_info:
        v_compo=views_info[key]['component']
        for vco in v_compo:
            com_name=vco[1]
            cpc=components[com_name]['components_papi_capi']
            cpr=components[com_name]['components_papi_router']
            cpt=components[com_name]['components_papi_template']
            v_key=key.split(".")[0]
            views_papi_capi=views[v_key]["views_papi_capi"]
            for cpcc in cpc:
                if cpcc in views_papi_capi:
                    views_papi_capi[cpcc]=list(set(views_papi_capi[cpcc]+cpc[cpcc]))
                else:
                    views_papi_capi[cpcc]=cpc[cpcc]
            for ckey in cpr:
                for cpcc in cpc:
                    
                        views[v_key]["views_papi_router"][ckey]=cpr[ckey]
            for tkey in cpt:
                for cpcc in cpc:
                    if cpcc.split(".")[-1]==tkey.split(".")[-1]:
                        cpttemplate=cpt[tkey]
                        for template in cpttemplate:
                            tcvr=components[template]["components_views_router"]
                            tcvc=components[template]["components_views_consumer"]
                            tcpc=components[template]["components_papi_capi"]
                            cpc[cpcc]=list(set(cpc[cpcc]+tcvr))
                            cpr[cpcc]=list(set(cpr[cpcc]+tcvc))
                            for tcpcc in tcpc:
                                if tcpcc in components[com_name]['components_papi_capi']:
                                    components[com_name]['components_papi_capi'][tcpcc]=list(set(components[com_name]['components_papi_capi'][tcpcc]+tcpc[tcpcc]))
                                else:
                                    components[com_name]['components_papi_capi'][tcpcc]=tcpc[tcpcc]
                           


    print("components")
    print(components)
    print("             ")
    print("             ")
    print("             ")

    print("views_info")
    print(views_info)
    print("             ")
    print("             ")
    print("             ")

    print("views")
    print(views)
    print("             ")
    print("             ")
    print("             ")

    
    for key in components:
        c=components[key]
        if len(c['components_papi_capi'].keys())!=0:
            for cpckey in c['components_papi_capi']:
                if cpckey not in papi_to_capi:
                    papi_to_capi[cpckey]=c['components_papi_capi'][cpckey]
                else:
                    papi_to_capi[cpckey]=list(set(papi_to_capi[cpckey]+c['components_papi_capi'][cpckey]))
    
    for key in views:
        v=views[key]
        if len(v['views_papi_capi'].keys())!=0:
            for vpckey in v['views_papi_capi']:
                if vpckey not in papi_to_capi:
                    papi_to_capi[vpckey]=v['views_papi_capi'][vpckey]
                else:
                    papi_to_capi[vpckey]=list(set(papi_to_capi[vpckey]+v['views_papi_capi'][vpckey]))
    

    print("papitocapi")
    print(papi_to_capi)
    print()
    print()

    for vi in views_info:
        script_router=views_info[vi]['script_router']
        script_router_new=[]
        for sr in script_router:
            sr=sr.replace("'","")
            if sr[0]=="/":
                script_router_new.append(sr)
        views_info[vi]['script_router']=script_router_new
        
        v_compo=views_info[vi]['component']
        views_info[vi]['component_script_router']=[]
        views_info[vi]['component_template_router']=[]
        for vc in v_compo:
            com_key=vc[0]+".vue"
            com_script_router=component_info[com_key]['router']
            com_template_router=component_info[com_key]['template_router']
            for csr in com_script_router:
                csr=csr.replace("'","")
                if csr[0]=="/" and csr not in views_info[vi]['component_script_router']:
                    views_info[vi]['component_script_router'].append(csr)
            for ctr in com_template_router[1]:
                ctr=ctr.replace("'","")
                if ctr[0]=="/" and ctr not in views_info[vi]['component_template_router']:
                    views_info[vi]['component_template_router'].append(ctr)

    for vi in views_info:
        script_router=views_info[vi]['script_router']
        script_router_new=[]
        for sri in range(len(script_router)):
            sr=script_router[sri]
            sr_temp=""
            occurrences=find_occurrences(sr,"+")
            if len(occurrences)!=0:
                o_i=0
                o_index=0
                for o in range(len(occurrences)):
                    oc=occurrences[o]
                    if o%2==0:
                        sr_temp+=sr[o_i:oc]+"{"+str(o_index)+"}"
                        o_index+=1
                    else:
                        o_i=oc+1
                if len(occurrences)%2==0 and occurrences[-1]<len(sr):
                    sr_temp+=sr[occurrences[-1]+1:]
            else:
                sr_temp=sr
            script_router_new.append(sr_temp)
        script_router=views_info[vi]['script_router']=script_router_new
        
        component_script_router=views_info[vi]['component_script_router']
        component_script_router_new=[]
        for csri in range(len(component_script_router)):
            csr=component_script_router[csri]
            csr_temp=""
            occurrences=find_occurrences(csr,"+")
            if len(occurrences)!=0:
                o_i=0
                o_index=0
                for o in range(len(occurrences)):
                    oc=occurrences[o]
                    if o%2==0:
                        csr_temp+=csr[o_i:oc]+"{"+str(o_index)+"}"
                        o_index+=1
                    else:
                        o_i=oc+1
                if len(occurrences)%2==0 and occurrences[-1]<len(sr):
                    csr_temp+=csr[occurrences[-1]+1:]
            else:
                csr_temp=csr
            component_script_router_new.append(csr_temp)
        views_info[vi]['component_script_router']=component_script_router_new
                
            
        
 
    router_detail=parse_router_views(router_file_path,router_origin_vue_path)
    print(router_detail)
    print("             ")
    print("             ")
    print("             ")
    
    for key in views_info:
        template_router=views_info[key]["template_router"][1]
        if len(template_router)==0:
            continue
        path_router=router_detail[0]
        view_router=router_detail[1]
        for tr in template_router:
            for pri in range(len(path_router)):
                pr =path_router[pri]
                if pr==tr:
                    view_key=view_router[pri].split("/")[-1]+".vue"
                    template_router_removeself=[]
                    for trr in template_router:
                        if trr!=tr:
                            template_router_removeself.append(trr)
                    views_info[view_key]["template_router"][1]=list(set(views_info[view_key]["template_router"][1]+template_router_removeself))
                    
            
            
    print("views_info")
    print(views_info)
    print("             ")
    print("             ")
    print("             ")    

    
    backend_result=parse_result(backend_result_file)
    SDP_L1=dict()
    skey=0
    for v_key in views:
        vpc=views[v_key]["views_papi_capi"]
        vpr=views[v_key]["views_papi_router"]
        for vpapi in vpc:
            SDP_L1[skey]=dict()
            SDP_L1[skey]["apis"]=dict()
            SDP_L1[skey]["apis"][vpapi]=vpc[vpapi]
            SDP_L1[skey]["page"]=v_key
            SDP_L1[skey]["neighbour"]=[]
            SDP_L1[skey]["permission"]=dict()
            SDP_L1[skey]["permission"]["SELECT"]=set()
            SDP_L1[skey]["permission"]["UPDATE"]=set()
            SDP_L1[skey]["permission"]["INSERT"]=set()
            SDP_L1[skey]["permission"]["DELETE"]=set()

            if vpapi in vpr:
                router_view=vpr[vpapi]
                for rv in router_view:
                    papi_page=rv.split("/")[-1]
                    if papi_page in views:
                        vrc=views[papi_page]["views_router_capi"]
                        rvpc=views[papi_page]["views_papi_capi"]
                        SDP_L1[skey]["apis"][vpapi]=list(set(SDP_L1[skey]["apis"][vpapi]+vrc))
                        for rkey in rvpc:
                            for vrcc in vrc:
                                if vrcc.split(".")[-1]==rkey.split(".")[-1]:
                                    SDP_L1[skey]["apis"][vpapi]=list(set(SDP_L1[skey]["apis"][vpapi]+rvpc[rkey]))
                    
            skey+=1

            
    backend_result=parse_result(backend_result_file)
    
    for key in SDP_L1:
        page=SDP_L1[key]["page"]
        apis=SDP_L1[key]["apis"]
        for api in apis:
            bpapi=find_backend_api(views_info,component_info,api)
            select=list(backend_result[bpapi]["SELECT"])
            wait_flag=False
            for s in select:
                if s.find("wait")!=-1:
                    wait_flag=True
            if wait_flag:
                continue
            view=page+".vue"
            print(api,select,view)
            for s in select:
                resource=s.split(",")[0]
                insert_neighbour_result,insert_neighbour_api_result=find_resource_insert_neighbour(views_info,resource,view,router_detail,backend_result)
                print(insert_neighbour_result,insert_neighbour_api_result)
                for inr in insert_neighbour_result:
                    SDP_L1[key]["permission"]["INSERT"].add(inr)
                for inar in insert_neighbour_api_result:
                    if "insert_apis" not in SDP_L1[key]:
                        SDP_L1[key]["insert_apis"]=set()
                    SDP_L1[key]["insert_apis"].add(inar)

                vapi=views_info[page+".vue"]["api"]
                vapi_map=views_info[page+".vue"]["api_map"]
                for vi in range(len(vapi)):
                    find_api=vapi[vi].split(".")[-1]
                    if find_api==api:
                        for vmi in range(len(vapi_map)):
                            vm=vapi_map[vmi]
                            if vm!=vapi_map[vi]:
                                insert_per=list(backend_result[vm]["INSERT"])
                                for ip in insert_per:
                                    if ip.split(",")[0]==resource:
                                        SDP_L1[key]["permission"]["INSERT"].add(ip)
                                        if "insert_apis" not in SDP_L1[key]:
                                            SDP_L1[key]["insert_apis"]=set()
                                            SDP_L1[key]["insert_apis"].add(vapi[vi])
                                    
            
        


    for view in views_info:
        api=views_info[view]["api"]
        api_map=views_info[view]["api_map"]
        for ai in range(len(api_map)):
            am=api_map[ai]
            print(am)
            if am not in backend_result:
                continue
            select=backend_result[am]["SELECT"]
            insert=backend_result[am]["INSERT"]
            delete=backend_result[am]["DELETE"]
            update=backend_result[am]["UPDATE"]
            print(am,select,insert,delete,update)
            if len(select)==0 and len(insert)==0 and len(delete)==0 and len(update)==0:
                SDP_L1[skey]=dict()
                SDP_L1[skey]["page"]=view.split(".")[0]
                SDP_L1[skey]["apis"]=dict()
                SDP_L1[skey]["ncp"]=[]
                SDP_L1[skey]["ncp"].append(api[ai])
                SDP_L1[skey]["neighbour"]=[]
                SDP_L1[skey]["permission"]=dict()
                SDP_L1[skey]["permission"]["SELECT"]=set()
                SDP_L1[skey]["permission"]["UPDATE"]=set()
                SDP_L1[skey]["permission"]["INSERT"]=set()
                SDP_L1[skey]["permission"]["DELETE"]=set()
                skey+=1


    
   
    for key in SDP_L1:
        if "apis" not in SDP_L1[key]:
            SDP_L1[key]["apis"]=dict()
        if "insert_apis" not in SDP_L1[key]:
            SDP_L1[key]["insert_apis"]=set()
    print("             ")
    print("             ")
    print("             ")

    for key in SDP_L1:
        apis=SDP_L1[key]["apis"]
        insert_apis=list(SDP_L1[key]["insert_apis"])
        for api in apis:
            permi=None
            aresult=find_backend_api_info(views_info,api,backend_result)
            select,delete,insert,update=None,None,None,None
            if aresult is None:
                continue
            select=list(aresult[0])
            if len(select)!=0:
                permi=select[0].split(",")[1]
                if permi=="wait":
                    continue
                SDP_L1[key]["permission"]["SELECT"].add(select[0])
            capis=apis[api]
            for capi in capis:
                cresult=find_backend_api_info(views_info,capi,backend_result)
                if cresult is not None:
                    select=list(cresult[0])
                    delete=list(cresult[1])
                    insert=list(cresult[2])
                    update=list(cresult[3])
                    for s in select:
                        s=s.replace("wait",permi)
                        SDP_L1[key]["permission"]["SELECT"].add(s)
                    for d in delete:
                        d=d.replace("wait",permi)
                        SDP_L1[key]["permission"]["DELETE"].add(d)
                    for ins in insert:
                        ins=ins.replace("wait",permi)
                        SDP_L1[key]["permission"]["INSERT"].add(ins)
                    for u in update:
                        u=u.replace("wait",permi)
                        SDP_L1[key]["permission"]["UPDATE"].add(u)
    

    for key in SDP_L1:
        page=SDP_L1[key]["page"]
        nei=[]
        for key1 in SDP_L1:
            if key1!=key and page==SDP_L1[key1]["page"]:
                nei.append(key1)
        SDP_L1[key]["neighbour"]=list(set(SDP_L1[key]["neighbour"]+nei))
        view=page+".vue"
        script_router=views_info[view]["script_router"]
        template_router=views_info[view]["template_router"][1]
        component_script_router=views_info[view]["component_script_router"]
        component_template_router=views_info[view]["component_template_router"]
        nei1=[]
        for sc in script_router:
            router_view=find_path_view(router_detail,sc)
            if router_view is None:
                continue
            router_view=router_view.split(".")[0]
            for key1 in SDP_L1:
                if key1!=key and SDP_L1[key1]["page"]==router_view:
                    nei1.append(key1)
        SDP_L1[key]["neighbour"]=list(set(SDP_L1[key]["neighbour"]+nei1))
        nei1=[]
        for sc in template_router:
            router_view=find_path_view(router_detail,sc)
            if router_view is None:
                continue
            router_view=router_view.split(".")[0]
            for key1 in SDP_L1:
                if key1!=key and SDP_L1[key1]["page"]==router_view:
                    nei1.append(key1)
        SDP_L1[key]["neighbour"]=list(set(SDP_L1[key]["neighbour"]+nei1))
        nei1=[]
        for sc in component_script_router:
            router_view=find_path_view(router_detail,sc)
            if router_view is None:
                continue
            router_view=router_view.split(".")[0]
            for key1 in SDP_L1:
                if key1!=key and SDP_L1[key1]["page"]==router_view:
                    nei1.append(key1)
        SDP_L1[key]["neighbour"]=list(set(SDP_L1[key]["neighbour"]+nei1))
        nei1=[]
        for sc in component_template_router:
            router_view=find_path_view(router_detail,sc)
            if router_view is None:
                continue
            router_view=router_view.split(".")[0]
            for key1 in SDP_L1:
                if key1!=key and SDP_L1[key1]["page"]==router_view:
                    nei1.append(key1)
        SDP_L1[key]["neighbour"]=list(set(SDP_L1[key]["neighbour"]+nei1))
            
        




    for key in SDP_L1:
        neighbour=SDP_L1[key]["neighbour"]
        kselect=SDP_L1[key]["permission"]["SELECT"]
        kupdate=SDP_L1[key]["permission"]["UPDATE"]
        kinsert=SDP_L1[key]["permission"]["INSERT"]
        kdelete=SDP_L1[key]["permission"]["DELETE"]
        neigh_new=[]
        for n in neighbour:
            nselect=SDP_L1[n]["permission"]["SELECT"]
            nupdate=SDP_L1[n]["permission"]["UPDATE"]
            ninsert=SDP_L1[n]["permission"]["INSERT"]
            ndelete=SDP_L1[n]["permission"]["DELETE"]
            for ks in kselect:
                kres=ks.split(",")[0]
                kper=ks.split(",")[1]
                for ns in nselect:
                    nres=ns.split(",")[0]
                    nper=ns.split(",")[1]
                    if kres==nres:
                        kuper=None
                        kdper=None
                        nuper=None
                        ndper=None
                        for ku in kupdate:
                            if ku.split(",")[0]==kres:
                                kuper=ku.split(",")[1]
                        for kd in kdelete:
                            if kd.split(",")[0]==kres:
                                kdper=kd.split(",")[1]
                        for nu in nupdate:
                            if nu.split(",")[0]==kres:
                                nuper=nu.split(",")[1]
                        for nd in ndelete:
                            if nd.split(",")[0]==kres:
                                ndper=nu.split(",")[1]
                        if kuper is None and kdper is None and nuper is None and ndper is None:
                            neigh_new.append(n)
                        if kuper is not None and nuper is not None and kuper==nuper:
                            if kdper is None and ndper is None:
                                neigh_new.append(n)
                            if kdper is not None and ndper is not None and kdper==ndper:
                                neigh_new.append(n)
                        if kdper is not None and ndper is not None and kdper==ndper:
                            if kuper is None and nuper is None:
                                neigh_new.append(n)
                            if kuper is not None and nuper is not None and kuper==nuper:
                                neigh_new.append(n)
        for n in neighbour:
            nselect=SDP_L1[n]["permission"]["SELECT"]
            nupdate=SDP_L1[n]["permission"]["UPDATE"]
            ninsert=SDP_L1[n]["permission"]["INSERT"]
            ndelete=SDP_L1[n]["permission"]["DELETE"]
            for m in neighbour:
                if n==m:
                    continue
                mselect=SDP_L1[m]["permission"]["SELECT"]
                mupdate=SDP_L1[m]["permission"]["UPDATE"]
                minsert=SDP_L1[m]["permission"]["INSERT"]
                mdelete=SDP_L1[m]["permission"]["DELETE"]
                for ns in nselect:
                    nres=ns.split(",")[0]
                    nper=ns.split(",")[1]
                    for ms in mselect:
                        mres=ms.split(",")[0]
                        mper=ms.split(",")[1]
                        if nres==mres:
                            nuper=None
                            ndper=None
                            muper=None
                            mdper=None
                            kuper=None
                            kdper=None
                            for nu in nupdate:
                                if nu.split(",")[0]==nres:
                                    nuper=nu.split(",")[1]
                            for nd in ndelete:
                                if nd.split(",")[0]==nres:
                                    ndper=nd.split(",")[1]
                            for mu in mupdate:
                                if mu.split(",")[0]==nres:
                                    muper=mu.split(",")[1]
                            for md in mdelete:
                                if md.split(",")[0]==nres:
                                    mdper=md.split(",")[1]
                            mnres_type=get_resource_type(nres)
                            find_ks=None
                            for ks in kselect:
                                kres=ks.split(",")[0]
                                if get_resource_type(kres)==mnres_type:
                                    find_ks=ks
                            if find_ks is None:
                                neigh_new=list(set(neigh_new+[n]))
                                neigh_new=list(set(neigh_new+[m]))
                                continue
                            for ku in kupdate:
                                if ku is not None and ku.split(",")[0]==find_ks.split(",")[0]:
                                    kuper=ku.split(",")[1]
                            for kd in kdelete:
                                if kd is not None and kd.split(",")[0]==find_ks.split(",")[0]:
                                    kdper=kd.split(",")[1]
                            equ=[0,0]
                            bigger=[0,0]
                            lower=[0,0]
                            if nuper is not None and kuper is not None:
                                if nuper==kuper:
                                    equ[0]=equ[0]+1
                                elif (nuper=="all" and kuper=="part") or (nuper=="all" and kuper=="userself") or (nuper=="part" and kuper=="userself"):
                                    bigger[0]=bigger[0]+1
                                else:
                                    lower[0]=lower[0]+1
                            if muper is not None and kuper is not None:
                                if muper==kuper:
                                    equ[1]=equ[1]+1
                                elif (muper=="all" and kuper=="part") or (muper=="all" and kuper=="userself") or (muper=="part" and kuper=="userself"):
                                    bigger[1]=bigger[1]+1
                                else:
                                    lower[1]=lower[1]+1
                            if equ[0]>equ[1]:
                                neigh_new=list(set(neigh_new+[n]))
                            elif equ[0]<equ[1]:
                                neigh_new=list(set(neigh_new+[m]))
                            else:
                                neigh_new=list(set(neigh_new+[n]))
                                neigh_new=list(set(neigh_new+[m]))
        SDP_L1[key]["neighbour"]=neigh_new

    print(SDP_L1)
    print("             ")
    print("             ")
    print("             ")
    write_file(str(SDP_L1))     
                    
    return


                         

if __name__ == '__main__':
    result_file = '/front_result.txt'
    print(sdp(result_file))
    
