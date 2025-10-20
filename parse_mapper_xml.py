import xml.etree.ElementTree as ET
import os



def get_mapper_mapping(file):
    tree = ET.parse(file)
    root = tree.getroot()
    for element in root.iter("mapper"):
        return element.attrib['namespace']
        
    
def get_mapper_mapping_information(directory):
    result=dict()
    for d in os.listdir(directory):
        
        result[d]=get_mapper_mapping(directory+"/"+d)
    return result

