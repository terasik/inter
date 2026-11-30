import json
from collections import namedtuple
import pytest
from obed.yavault import get_loader


Para=namedtuple('Para', 'key, value, expected, changed', defaults=(True,))

# json,yaml files
JDF="json_test_dict.json"
JLF="json_test_list.json"
YDF="yaml_test_dict.yaml"
YLF="yaml_test_list.yaml"
JTF="tmp.json"

# dict,list objects from json,yaml files
DO={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}}  
LO=["a", "ona", "wsö", "пела"]
SO="akiba ustal"

# setval command cases
SETVAL_NORM_ONE = Para(key="a", value="[]", expected={ "a": [], "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}})
SETVAL_NORM_MORE = Para(key="by[1] no:budet", value="akiba", expected={ "a": "ona", "by": ["skazala", "akiba", 1, 0], "no": {"zimy": "ne", "budet": "akiba"}})
SETVAL_NORM_ALL = Para(key="", value="'{\"w\": \"tumane\"}'", expected={ "w": "tumane"})
SETVAL_NORM_NEW_ONE = Para(key="n", value="3", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}, "n": 3})
SETVAL_NORM_NEW_MORE = Para(key="n1 n2", value="smetana", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}, "n1": "smetana", "n2": "smetana"})
SETVAL_NORM_NO_CHANGE = Para(key="a", value="ona", expected=DO, changed=False)
SETVAL_NORM_CHANGE_MIX = Para(key="a n", value="ona", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}, "n": "ona"})
SETVAL_NORM_NEW_DEEP = Para(key="no:wot", value='["aprel\'"]', expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o..", "wot": ["aprel'"]}})
SETVAL_NORM_DEEP_NP = Para(key="no:zimy:ne:budet", value="ona", expected=DO, changed=False)

# setval with * command cases
SETVAL_WILD_ALL = Para(key="*", value="glaza", expected={ "a": "glaza", "by": "glaza", "no": "glaza"})
SETVAL_WILD_LIST = Para(key="by[*]", value="[0]", expected={ "a": "ona", "by": [[0], [0], [0], [0]], "no": {"zimy": "ne", "budet": "o.."}})
SETVAL_WILD_DICT = Para(key="no:*", value="rebus", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "rebus", "budet": "rebus"}})
SETVAL_WILD_MORE = Para(key="no:* by[*]", value="7", expected={ "a": "ona", "by": [7, 7, 7, 7], "no": {"zimy": 7, "budet": 7}})
SETVAL_WILD_DEP = Para(key="no* no*:*", value="4t~", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "no": {"zimy": "ne", "budet": "o.."}, "no*": "4t~"})

# parametrize lists
PARA_SETVAL_NORM = [SETVAL_NORM_ONE, SETVAL_NORM_MORE, SETVAL_NORM_ALL, SETVAL_NORM_NEW_ONE, SETVAL_NORM_NEW_MORE,SETVAL_NORM_NO_CHANGE,SETVAL_NORM_CHANGE_MIX,SETVAL_NORM_NEW_DEEP,SETVAL_NORM_DEEP_NP]
PARA_SETVAL_WILD = [SETVAL_WILD_ALL, SETVAL_WILD_LIST, SETVAL_WILD_DICT, SETVAL_WILD_MORE, SETVAL_WILD_DEP]

# new command yaml cases
NEW_YAML_OK=[ ("[]", []), ("akiba", "akiba"), ("1", 1), ("'se: fo\nsu: ma'", {"se": "fo", "su": "ma"})]
NEW_YAML_ERROR=['{"se": "fo}', "ba: *la" ]

def load_json_file(path):
    with open(path) as f:
        j=json.load(f)
    return j

def load_yaml_file(path):
    with open(path) as f:
        y=yaml.load(f, Loader=get_loader())
    return y

@pytest.fixture
def json_dict():
    #return load_json_file(JDF)
    return DO

@pytest.fixture
def json_list():
    #return load_json_file(JLF)
    return LO

@pytest.fixture
def json_tmp():
    return load_json_file(JTF)

@pytest.fixture
def yaml_dict():
    #return load_yaml_file(YDF)
    return DO 

@pytest.fixture
def yaml_list():
    #return load_yaml_file(YLF)
    return LO

@pytest.fixture
def yaml_str():
    return SO

#def setval_norm_one_key():
#    key="

def restore_json_obj_no_save(obed_inst):
    obed_inst.do_close("-n")
    obed_inst.do_new(f"-j '{json.dumps(DO)}'") 

def restore_json_obj_save(obed_inst):
    obed_inst.do_save(f"{JTF}")
    obed_inst.do_close("")
    obed_inst.do_new(f"-j '{json.dumps(DO)}'") 

def restore_from_hist(obed_inst, hist_nr=-1):
    obed_inst.do_restore(f"{hist_nr}")
