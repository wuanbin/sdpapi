import javalang
import os

def read_file_as_str(file_path):
    if not os.path.isfile(file_path):
        raise TypeError(file_path + " does not exist")
    all_the_text = open(file_path).read()
    return all_the_text





def get_file_method_information(file):
    try:
        fd = open(file, "r",encoding='utf-8')
        class_api_path=""
        tree = javalang.parse.parse(fd.read())
        methods=[]
        for m in tree.types[0].methods:
            methods.append(m.name)
        return methods
    except Exception as e:
        #print(e)
        return None
    
def get_method_information(directory):
    result=dict()
    for d in os.listdir(directory):
        result[d]=get_file_method_information(directory+"/"+d)
    return result

