import json
from collections import namedtuple
import pytest
from obed.yavault import get_loader


Para=namedtuple('Para', 'key, value, expected, changed, onlyref', defaults=(True,True))

# json,yaml files
JDF="json_test_dict.json"
JLF="json_test_list.json"
YDF="yaml_test_dict.yaml"
YLF="yaml_test_list.yaml"
JTF="tmp.json"

# dict,list objects from json,yaml files
DO={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}}  
LO=["a", "ona", "wsö", "пела"]
SO="akiba ustal"

# setval command cases
SETVAL_NORM_ONE = Para(key="a", value="[]", expected={ "a": [], "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}})
SETVAL_NORM_MORE = Para(key="by[1] su:budet", value="akiba", expected={ "a": "ona", "by": ["skazala", "akiba", 1, 0], "su": {"zimy": "ne", "budet": "akiba"}})
SETVAL_NORM_ALL = Para(key="", value="'{\"w\": \"tumane\"}'", expected={ "w": "tumane"})
SETVAL_NORM_NEW_ONE = Para(key="n", value="3", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "n": 3})
SETVAL_NORM_NEW_MORE = Para(key="n1 n2", value="smetana", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "n1": "smetana", "n2": "smetana"})
SETVAL_NORM_NO_CHANGE = Para(key="a", value="ona", expected=DO, changed=False)
SETVAL_NORM_CHANGE_MIX = Para(key="a n", value="ona", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "n": "ona"})
SETVAL_NORM_NEW_DEEP = Para(key="su:wot", value='["aprel\'"]', expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o..", "wot": ["aprel'"]}})
SETVAL_NORM_DEEP_NP = Para(key="su:zimy:ne:budet", value="ona", expected=DO, changed=False)

# setval with * command cases
SETVAL_WILD_ALL = Para(key="*", value="glaza", expected={ "a": "glaza", "by": "glaza", "su": "glaza"})
SETVAL_WILD_LIST = Para(key="by[*]", value="[0]", expected={ "a": "ona", "by": [[0], [0], [0], [0]], "su": {"zimy": "ne", "budet": "o.."}})
SETVAL_WILD_DICT = Para(key="su:*", value="rebus", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "rebus", "budet": "rebus"}})
SETVAL_WILD_MORE = Para(key="su:* by[*]", value="7", expected={ "a": "ona", "by": [7, 7, 7, 7], "su": {"zimy": 7, "budet": 7}})
SETVAL_WILD_DEP = Para(key="su* no*:*", value="4t~", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "su*": "4t~"})

# setval with --take-from
SETVAL_TAKE_STR=Para(key="b", value="a", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "b": "ona"}, onlyref=False)
SETVAL_TAKE_INT=Para(key="b", value="by[2]", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "b": 1}, onlyref=False)
SETVAL_TAKE_DICT=Para(key="b", value="su", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "b": {"zimy": "ne", "budet": "o.."}})
SETVAL_TAKE_LIST=Para(key="b", value="by", expected={ "a": "ona", "by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}, "b": ["skazala", "net", 1, 0]})

# setval with -g option
# (key,len)
SETVAL_GENSEC=[ 
    ("a", None),
    ("su:budet", 10),
    ("b", 15)
]
    

# parametrize lists
PARA_SETVAL_NORM = [SETVAL_NORM_ONE, SETVAL_NORM_MORE, SETVAL_NORM_ALL, SETVAL_NORM_NEW_ONE, SETVAL_NORM_NEW_MORE,SETVAL_NORM_NO_CHANGE,SETVAL_NORM_CHANGE_MIX,SETVAL_NORM_NEW_DEEP,SETVAL_NORM_DEEP_NP]
PARA_SETVAL_WILD = [SETVAL_WILD_ALL, SETVAL_WILD_LIST, SETVAL_WILD_DICT, SETVAL_WILD_MORE, SETVAL_WILD_DEP]
PARA_SETVAL_TAKE = [SETVAL_TAKE_STR,SETVAL_TAKE_INT,SETVAL_TAKE_DICT,SETVAL_TAKE_LIST]

# delete command cases
DELETE_ONE = Para(key="a", value="", expected={"by": ["skazala", "net", 1, 0], "su": {"zimy": "ne", "budet": "o.."}})
DELETE_MORE = Para(key="a by[0] su:zimy", value="", expected={ "by": ["net", 1, 0], "su": {"budet": "o.."}})
DELETE_ALL = Para(key="", value="", expected={})
DELETE_NP = Para(key="b", value="", expected=DO, changed=False)
DELETE_IDX_ERROR = Para(key="by[6]", value="", expected=DO, changed=False)

PARA_DELETE=[DELETE_ONE,DELETE_MORE,DELETE_ALL,DELETE_NP,DELETE_IDX_ERROR]

# append to whole
APPEND_WHOLE_ONE = Para(key="", value="bog", expected=["a", "ona", "wsö", "пела", "bog"])
APPEND_WHOLE_MORE = Para(key="", value="bog ne znal 4", expected=["a", "ona", "wsö", "пела", "bog", "ne", "znal", 4])
PARA_APPEND_WHOLE = [APPEND_WHOLE_ONE,APPEND_WHOLE_MORE]

# append to certain obj keys
APPEND_SOME_ONE = Para(key="by", value="pitekantrop", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, "pitekantrop"], "su": {"zimy": "ne", "budet": "o.."}})
APPEND_SOME_NP_DICT = Para(key="su:zimy", value="pitekantrop", expected=DO, changed=False)
APPEND_SOME_NP_NOT_EXIST = Para(key="b", value="pitekantrop", expected=DO, changed=False)
PARA_APPEND_SOME = [ APPEND_SOME_ONE, APPEND_SOME_NP_DICT, APPEND_SOME_NP_NOT_EXIST]

# append with --take-from option
APPEND_TAKE_1 = Para(key="by", value="a", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, "ona"], "su": {"zimy": "ne", "budet": "o.."}})
APPEND_TAKE_2 = Para(key="by", value="su:zimy", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, "ne"], "su": {"zimy": "ne", "budet": "o.."}})
APPEND_TAKE_DICT = Para(key="by", value="su", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, {"zimy": "ne", "budet": "o.."}], "su": {"zimy": "ne", "budet": "o.."}})
APPEND_TAKE_THEM_SELF = Para(key="by", value="by[0]", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, "skazala"], "su": {"zimy": "ne", "budet": "o.."}})
APPEND_TAKE_NP =Para(key="by", value="b", expected={ "a": "ona", "by": ["skazala", "net", 1, 0, None], "su": {"zimy": "ne", "budet": "o.."}})
PARA_APPEND_TAKE=[APPEND_TAKE_1,APPEND_TAKE_2,APPEND_TAKE_DICT,APPEND_TAKE_THEM_SELF,APPEND_TAKE_NP]

# append gensec
# (cnt, len)
APPEND_GENSEC=[
    (None, None),
    (2, None),
    (3, 15)
]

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
