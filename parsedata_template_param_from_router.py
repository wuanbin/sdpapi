import json
import os





def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path).read()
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



def parse_template_param_from_router(file_path):

    analy_dict=json.loads(s=read_file_as_str(file_path))
    childrens=analy_dict
    depth=[-1]
    result=[]
    while True:
        depth[-1]=depth[-1]+1
        cresult=get_child(childrens,depth)
        if cresult==-2:
            break
        elif cresult==-1:
            depth.pop(-1)
        else:
            if 'type' in cresult:
                ctype=cresult['type']
                try:
                    if ctype==5 and cresult['content']['ast']['type']=="AssignmentExpression" and cresult['content']['ast']['operator']=='=':
                        content= cresult['content']['content']
                        if content.find("route.params")!=-1:
                            fresult=cresult['content']['ast']['left']['name']
                            result.append(fresult)
                except:
                    continue
            last_child=get_last_child(childrens,depth)
            if 'children' in  last_child:
                depth.append(-1)
    if len(result)==0:
        return None
    return result
            
        
        
            
            
   
