from importlib.metadata import version
import os
import json
import pytest
import cmd2
from obed.obed import Obed
from obed.defs import DEF_OBJ

from defs import *



obed_inst=Obed()

def test_obed_inst_invoke():
    assert isinstance(obed_inst,Obed)

def test_obed_version():
    obed_inst.do_version("")
    assert version("obed") == obed_inst._obed_ret

class TestLoadClose:

    def test_load(self, json_dict):
        obed_inst.do_load(JDF)
        assert obed_inst.obj==json_dict
        assert not obed_inst.changed

    def test_close_wo_saving(self):
        obed_inst.do_close("-n")
        assert obed_inst.obj_type is None, "load/close: reseting object type failed"
        assert obed_inst.obj is None, "load/close: reseting object failed"
        assert not obed_inst.changed, "load/close: reseting changed failed"

    def test_close_w_save(self, json_dict, json_tmp):
        obed_inst.do_load(JDF)
        obed_inst.do_setval("-v []")
        obed_inst.do_save(JTF)
        obed_inst.do_close("")
        assert os.path.isfile(JTF)
        assert json_tmp == []
        
        
    
class TestGensec:
    @pytest.mark.parametrize("cnt", [1, 5, 9])
    def test_gensec_cnt(self, cnt):
        obed_inst.do_gensec(f"-c {cnt}")
        assert cnt == len(obed_inst._obed_ret)

    #@pytest.mark.xfail
    @pytest.mark.xfail(raises=cmd2.exceptions.Cmd2ArgparseError)
    @pytest.mark.parametrize("cnt", [0, 99])
    def test_gensec_cnt_fail(self, cnt):
        obed_inst.do_gensec(f"-c {cnt}")
        assert cnt == len(obed_inst._obed_ret)

    @pytest.mark.parametrize("plen", [10, 30])
    def test_gensec_len(self, plen):
        obed_inst.do_gensec(f"-l {plen}")
        assert plen == len(obed_inst._obed_ret[0])


class TestNew:
    @pytest.mark.xfail(raises=cmd2.exceptions.Cmd2ArgparseError)
    def test_new_no_type_fail(self):
        obed_inst.do_close("-n")
        obed_inst.do_new("[]")
        assert obed_inst.obj is None
        
    def test_new_json_ok(self):
        obed_inst.do_close("-n")
        obed_inst.do_new("-j []")
        assert obed_inst.obj==list()
        assert obed_inst.changed

    def test_new_json_default(self):
        obed_inst.do_close("-n")
        obed_inst.do_new("-j")
        assert obed_inst.obj == DEF_OBJ
        assert obed_inst.changed

    def test_new_json_error(self, capsys):
        obed_inst.do_close("-n")
        obed_inst.do_new("-j abc")
        capt=capsys.readouterr()
        assert "converting to json failed with error" in capt.err
        assert obed_inst.obj is None
        assert obed_inst.obj_type is None
        assert not obed_inst.changed

    @pytest.mark.parametrize("arg,expected", NEW_YAML_OK)
    def test_new_yaml_ok(self, arg, expected):
        obed_inst.do_close("-n")
        obed_inst.do_new(f"-y {arg}")
        assert obed_inst.obj==expected
        assert obed_inst.changed
        
    def test_new_yaml_default(self):
        obed_inst.do_close("-n")
        obed_inst.do_new("-y")
        assert obed_inst.obj == DEF_OBJ
        assert obed_inst.changed

    @pytest.mark.parametrize("arg", NEW_YAML_ERROR)
    def test_new_yaml_error(self, arg, capsys):
        obed_inst.do_close("-n")
        obed_inst.do_new(f"-y '{arg}'")
        capt=capsys.readouterr()
        assert "converting to yaml failed with error" in capt.err
        assert obed_inst.obj is None
        assert not obed_inst.changed

class TestSetval:
    @pytest.mark.parametrize("para", PARA_SETVAL_NORM)
    def test_setval_norm(self, para):
        obed_inst.do_close("-n")
        obed_inst.do_load(JDF)
        obed_inst.do_setval(f"{para.key} -v {para.value}")
        assert obed_inst.obj==para.expected, "setval norm: obed_inst.obj is different than expected"
        assert obed_inst.changed==para.changed, "setval norm: obed_inst.changed is different than expected"
        
    @pytest.mark.parametrize("para", PARA_SETVAL_WILD)
    def test_setval_wild(self, para):
        obed_inst.do_close("-n")
        obed_inst.do_load(JDF)
        obed_inst.do_setval(f"{para.key} -v {para.value}")
        assert obed_inst.obj==para.expected, "setval wild: obed_inst.obj is different than expected"
        assert obed_inst.changed==para.changed, "setval wild: obed_inst.changed is different than expected"
