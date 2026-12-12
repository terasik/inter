#!/usr/bin/env python3
"""
obed package file with Obed class. 
Obed class implements cmd2 commands to handle yaml or json objects.
to get help type after start of obed script:
> help
or
> help CMD
or (for the most commands)
> CMD --help
"""
import sys
import re
import os
from time import sleep
from copy import deepcopy
from importlib.metadata import version
import json
import yaml
import cmd2
from obed.objaction import ObjAction
from obed.utils import *
from obed.argparsers import ObedArgParsers
from obed.secrets import ObedVault
from obed.yavault import VaultData, get_loader
from obed.defs import VAULT_FORMAT_12, DEF_WAIT_SEC, DEF_OBJ
from rich.style import Style
from rich.text import Text

BLUE_STYLE=Style(color="bright_blue")
CMD2_NEW=True
try:
    CMD2_VERS=int(version("cmd2").strip()[0])
    if CMD2_VERS<=2:
        CMD2_NEW=False
except:
    print("ERROR: can't detect version of cmd2 package. using rich stylerich styless")



class Obed(ObjAction, ObedArgParsers, ObedVault):

    """ Obed class inherits from
    ObjAction - with methods from cmd2.Cmd class and functions
                        to handle with obj tabcompletion and values
    ObedArgParsers - class with cmd2.Cmd2ArgumentParser definitions
                        for a lot of implemented commands
    ObedVault - class to handle ansible vault data and vault command 
    """

    def __init__(self):
        super().__init__()
        self.prompt="> "
        self.wrk_file=None
        self.changed=False
        self.vault_format_12=VAULT_FORMAT_12
        self.vault_data=VaultData.vault_data
        self._add_settables()
        self.obj_type=None
        self._obed_ret=None
        self._cmd_args=None

    def _add_settables(self):
        """ add possibility to set ansible
        vault format. default format is 1.1
        """
        self.add_settable(
            cmd2.Settable("vault_format_12", bool, "Using ansible vault format 1.2", self)
        )


    def _reset(self):
        """ reset after closing object
        """ 
        self.obj_hist.clear()
        self.wrk_file=None
        self.obj=None
        self.changed=False
        self.obj_type=None  
        self._obed_ret=None
        self._cmd_args=None
    
    def object_choice_provider(self):
        """ returns elements path of object
        """
        return self.compl_list

    def warn(self, warn_msg=""):
        """ wrapper for pwarning function of cmd2
        """
        self.pwarning(warn_msg)


    ############# version ##########################
    def do_version(self, _):
        """ show version of obed package
        usage:
            version
        """
        v=version('obed')
        self.poutput(v)
        self._obed_ret=v


    ############# new ##########################
    @close_at_first
    def _new(self, args):
        obj={}
        if args.json:
            if args.obj_str:
                try:
                    obj=convert_to_json(args.obj_str)
                except json.JSONDecodeError as jexc:
                    self.perror(f"converting to json failed with error: {jexc}")
                    return
                except Exception as oexc:
                    self.perror(f"error (type={type(oexc).__name__}) while creating new json object: {oexc}")
                    return
            else:
                self.pwarning(f"empty value provided. setting object to {DEF_OBJ}")
            self.obj_type="json"
        elif args.yaml:
            if args.obj_str:
                try:
                    obj=yaml.load(args.obj_str, Loader=get_loader())
                except yaml.YAMLError as yexc:
                    self.perror(f"converting to yaml failed with error: {yexc}")
                    return
                except Exception as oexc:
                    self.perror(f"error (type={type(oexc).__name__}) while creating new yaml object: {oexc}")
                    return
            else:
                self.pwarning(f"empty value provided. setting object to {DEF_OBJ}")
            self.obj_type="yaml"
        else:
            self.perror("no info about obj type. please try again")
            return 
        self.obj=obj
        self.changed=True
        print
        return True
    
    @cmd2.with_argparser(ObedArgParsers.new_parser)
    def do_new(self, args):
        """  create new  object 
        usage:
            new                     - new empty '{}' json object
            new -j [object_string]  - new json object from string. defaults to {}
            new -y [object_string]  - new yaml object from string. defaults to {}
        example:
            new -j '{"a": [1, 2, "c"]}' - creating new dict json object
        """
        self._obed_ret=self._new(args)


    ############# open ##########################
    @close_at_first
    def _open(self, args):
        """ load json or yaml file and save loaded object
        to self.obj
        """
        try:
            obj=load_json(args.file[0])
            self.psuccess("loaded file as json")
            self.obj_type="json"
        except json.JSONDecodeError as jexc:
            self.pwarning(f"json loader failed with error: {jexc}. trying yaml loader")
            try:
                obj=load_yaml(args.file[0])
                if not isinstance(obj, (dict,list)):
                    self.pwarning("yaml loaded object is not instance of list or dict")
                self.obj_type="yaml"
                self.psuccess("loaded file as yaml")
            except yaml.YAMLError as yexc:
                self.perror(f"yaml loader failed with error: {yexc}")
                #raise TypeError("neither json nor yaml loaders has worked to open file: %s" % args.file[0])
                self.perror("neither json nor yaml loaders has worked to open file: %s" % args.file[0])
                return 
        except Exception as oexc:
            self.perror(f"error (type={type(oexc).__name__}) while opening file {args.file[0]}: {oexc}")
            return
        self.wrk_file=args.file[0]
        self.obj=obj
        return True
  
    @cmd2.with_argparser(ObedArgParsers.open_parser)
    def do_open(self, args):
        """ load json/yaml from file
        usage:
            open file     - load file as json
        """
        self._obed_ret=self._open(args)

    do_load=do_open

      
    ############### save ########################
    @open_at_first
    def _save(self, args):
        """ save objects to files """
        if not self.wrk_file and not args.file:
            self.perror("please provide file name to save object")
            return
        if self.wrk_file and not args.file:
            #self.poutput("save object to current opened file: %s" % self.wrk_file)
            file_to_write=self.wrk_file
        else:
            #self.poutput("save object to file: %s" % args.file[0])
            file_to_write=args.file[0]
        if args.type=="json" or (not args.type and self.obj_type=="json"):
            self.poutput("saving object as json to %s" % file_to_write)
            dump_json(self.obj, file_to_write)
        elif args.type=="yaml" or (not args.type and self.obj_type=="yaml"):
            self.poutput("saving object as yaml to %s" % file_to_write)
            dump_yaml(self.obj, file_to_write)
        else:
            self.perror("which type of object should be used to save this object...")
            return 
        self.changed=False
        return file_to_write
      
    @cmd2.with_argparser(ObedArgParsers.save_parser)
    def do_save(self, args):
        """ save object to file
        usage:
            save                              - save object to loaded/opened filed
            save [file] [-t json] [-t yaml]   - save object to file as yaml or json

        notice:
            if no '-t' option provided, self detected object type will be used
        """
        #print("save args: %s" % args)
        self._obed_ret=self._save(args)


    ##################### show hist ###################
    @cmd2.with_argument_list
    def do_showhist(self, args):
        """ show object history entries 
        usage:
            showhist              - show all object history entries
            showhist [nr [nr..]]  - show certain object history entries
                              examples for nr:
                                0 -> first change
                                1 -> second change
                               -1 -> last change
                               -2 -> last-1 change
        """
        hist_iter=args if args else list(range(len(self.obj_hist)))
        for c in hist_iter:
            if CMD2_NEW:
                self.poutput(Text(f"hist Nr. {c} ->", style=BLUE_STYLE))
            else:
                self.poutput(cmd2.ansi.style("hist Nr. %s -> "%c, fg=cmd2.Fg["LIGHT_BLUE"] ))
            try:
                _c=int(c)
                self.poutput("%s" % obj_dumps(self.obj_hist[_c], self.obj_type))
            except (ValueError, IndexError) as e:
                self.pwarning(f"argument '{c}' is out of range or can't be converted to int. argument will be skipped")
        self._obed_ret=None

    def complete_showhist(self, text, line, begidx, endidx):
        """ completion for print 
        """
        return self.basic_complete(text, line, begidx, endidx, match_against=self.hist_choice_provider())


    ##################### close #####################
    @open_at_first
    def _close_with_deco(self, args):
        """ wrapper for close with decorator
        """
        return self._close(args)

    def _close(self, args):
        """ close objects 
        """
        #if len(self.obj_hist):
        if self.changed and not args.no_save:
            i=self.read_input("save object before closing? ", 
                        completion_mode=cmd2.CompletionMode.CUSTOM, 
                        choices=["yes", "no"])
            if re.match("yes|ja|y|j", i, re.I):
                if not self.wrk_file: 
                    file_to_write=self.read_input("saving object to: ", 
                          completion_mode=cmd2.CompletionMode.CUSTOM, 
                          completer=cmd2.Cmd.path_complete)
                else:
                    file_to_write=self.wrk_file
                if self.obj_type=="json":
                    self.poutput("saving object as json to %s" % file_to_write)
                    dump_json(self.obj, file_to_write)
                elif self.obj_type=="yaml":
                    self.poutput("saving object as yaml to %s" % file_to_write)
                    dump_yaml(self.obj, file_to_write)
                else:
                    self.perror("which type of object should be used to save this object...")
                    return 
            elif re.match("no|nein|n", i, re.I):
                self.poutput("don't saving any changes")
            else:
                self.perror("ambiguously answer. please call close again")
                return 
        self._reset()
        #return True

    @cmd2.with_argparser(ObedArgParsers.close_parser)
    def do_close(self, args):
        """ close objects 
        usage:
            close [-s]    - close with saving changes
            close -n      - close wthout saving
        """
        #self.poutput("close args %s" % args)
        self._obed_ret=self._close_with_deco( args)


    ##################### quit,exit #####################
    @cmd2.with_argparser(ObedArgParsers.close_parser)
    def do_quit(self, args):
        """ override built in quit command
        usage:
            quit [-s]     - exit. if you have unsaved changes, you will be asked to save it
            quit -n       - exit without saving changes
            quit -h       - print help for quit/exit command
        """
        self._obed_ret=self._close(args)
        return True

    do_exit=do_quit

    
    ##################### print #####################
    @cmd2.with_argument_list
    @open_at_first
    def do_print(self, args):
        """print object to stdout 
        usage:
            print                   - print whole object
            print [path [path ..]]  - print one or more object elements described by path
        """
        if not args:
            self.poutput(obj_dumps(self.obj, self.obj_type))
        else:
            for e in args:
                if CMD2_NEW:
                    #self.poutput(f"{e} ->")
                    self.poutput(Text(f"{e} ->", style=BLUE_STYLE))
                else:
                    self.poutput(cmd2.ansi.style("%s -> "%e, fg=cmd2.Fg["LIGHT_BLUE"] ))
                res=self.get_value(e)
                for r in res:
                    self.poutput("%s" % obj_dumps(r, self.obj_type))

    def complete_print(self, text, line, begidx, endidx):
        """ completion for print """
        return self.delimiter_complete(text, line, begidx, endidx, match_against=self.compl_list, delimiter=":")


    ##################### delete #####################
    @open_at_first
    def _delete(self, args):
        """ delete elements from object 
        usage:
            delete path [path ..]  - delete one or more object elements described by path
        """
        changed=[]
        del_iter=args.elements if args.elements else [""]
        for e in del_iter:
           changed.append(self.delete_element(e))
        self.changed=any(changed)
        return self.changed
  
    @cmd2.with_argparser(ObedArgParsers.delete_parser)
    def do_delete(self, args):
        self._obed_ret=self._delete(args)

    
    ###################### set_val ########################
    @open_at_first
    def _setval(self, args):
        """ set value of object element """
        value=self.get_args_value(args)
        changed=[]
        set_iter=args.elements if args.elements else [""]
        for ele in set_iter:
            changed.append(self.set_value(ele,value))
        self.changed=any(changed)
        return self.changed

    @cmd2.with_argparser(ObedArgParsers.setval_parser)
    @save_args
    def do_setval(self, args):
        """ set value of json  object element(s)
        usage:
            setval [path [path ...]] -v value     - set value of whole object, one or more elements desribed by path
            setval -h                             - show help for setval command
        """
        #self.poutput("setting %s to %s" % (args.elements, args.value[0]))
        self._obed_ret=self._setval(args)
  

    ###################### set_vault_val ########################
    @open_at_first
    def _setval_vault(self, args):
        """ set value of object element """
        value=self.get_args_value(args)
        changed=[]
        set_iter=args.elements if args.elements else [""]
        for ele in set_iter:
            changed.append(self.set_value_vault(ele,value,args.vault_id))
        # was it really changed ?
        self.changed=any(changed)
        return self.changed

    @cmd2.with_argparser(ObedArgParsers.setval_vault_parser)
    @save_args
    def do_setval_vault(self, args):
        """ set value of object element as vault
        """
        #self.poutput("setting %s to %s" % (args.elements, args.value[0]))
        self._obed_ret=self._setval_vault(args)


    ###################### append to list ########################
    @open_at_first
    def _append(self, args):
        """ append value of object element """
        changed=[]
        values=self.get_args_values(args)
        append_iter=args.elements if args.elements else [""]
        for ele in append_iter:
            for value in values:
                changed.append(self.append_value(ele, value))
        self.changed=any(changed)
        return self.changed
  
    @cmd2.with_argparser(ObedArgParsers.append_parser)
    @save_args
    def do_append(self, args):
        """ append value of object element """
        self._obed_ret=self._append(args)


    ###################### append vault to list ########################
    @open_at_first
    def _append_vault(self, args):
        """ append vault value of object element """
        values=self.get_args_values(args)
        changed=[]
        append_iter=args.elements if args.elements else [""]
        for ele in append_iter:
            for value in values:
                changed.append(self.append_value_vault(ele, value, args.vault_id))
        self.changed=any(changed)
        return self.changed
  
    @cmd2.with_argparser(ObedArgParsers.append_vault_parser)
    @save_args
    def do_append_vault(self, args):
        """ append vault value of object element """
        self._obed_ret=self._append_vault(args)


    ###################### vault ########################
    @cmd2.with_argparser(ObedArgParsers.vault_parser)
    def do_vault(self, args):
        """ handling of vault data
        """
        self._obed_ret=self.handle_vault_args(args)


    ################### compl test #######################
    @cmd2.with_argparser(ObedArgParsers.compl_test_parser)
    def do_compl_test(self, args):
        """ element completion test
        usage:
            compl_test -c ELEMENT [ELEMENT .. ]   - completion with choice provider
            compl_test -d ELEMENT [ELEMENT .. ]   - completion with delimiter completer
        """
        self.poutput("compl test: %s" % (args))


    ################### wait,sleep #######################
    @cmd2.with_argument_list
    def do_wait(self, args):
        """ wait some seconds
        usage:
            wait [SECONDS]   - wait/sleep for SECONDS. if no SECONDS provided wait for 1s
        """
        if args:
            for arg in args:
                try:
                    sec_to_sleep=int(arg)
                    if sec_to_sleep < 1:
                        sec_to_sleep=DEF_WAIT_SEC
                    elif sec_to_sleep > 10:
                        self.pwarning(f"max wait time is 10s")
                        sec_to_sleep=10
                except:
                    self.pwarning(f"can't convert arg '{arg}' to int. sleeping {DEF_WAIT_SEC}s")
                    sec_to_sleep=DEF_WAIT_SEC
                sleep(sec_to_sleep)
                self._obed_ret=sec_to_sleep
        else:
            sleep(DEF_WAIT_SEC)
            self._obed_ret=DEF_WAIT_SEC
        

    ######################### restore ######################
    @open_at_first
    def _restore(self, args):
        """ restor help function
        current object will be saved and after restore
        appended to object history
        """
        hist_idx=args.hist_idx
        self.poutput("restoring obj from hist nr. %s" % hist_idx)
        try:
            curr_obj=deepcopy(self.obj)
            self.obj=deepcopy(self.obj_hist[hist_idx])
            self.obj_hist.append(curr_obj)
        except IndexError:
            self.perror(f"history index {hist_index} doesn't exist")
            return 
        self.changed=True
        return self.changed

    @cmd2.with_argparser(ObedArgParsers.restore_parser)
    def do_restore(self, args):
        """ restore object from object hist
        usage:
            restore [history_index]  -  restore object from history with history_index
                                  default history_index=-1 (last change)
                                  examples for history_index:
                                     0  -> first change
                                     1  -> second change
                                    -1  -> last change
                                    -2  -> last-1 change
        """
        self._obed_ret=self._restore(args)


    ######################### gen secret ######################
    @cmd2.with_argparser(ObedArgParsers.gensec_parser)
    def do_gensec(self, args):
        """ generate password, token
        usage:
            gensec            - generate one password with length=17
            gensec -l 25      - generate one password with length=25
            gensec -c 3       - generate 3 passwords
            gensec -t         - generate one url safe token
        """
        secrets=gen_secrets(**vars(args))
        for c, s in enumerate(secrets):
            self.poutput(s)
        self._obed_ret=secrets
   
 
def run():
    """ enter the void """
    handle_tty("save")
    handle_examples()
    rc=1
    try:
        c = Obed()
        rc=c.cmdloop()
    except Exception as exc:
        print(f"something in the way... {type(exc).__name__}: {exc}") 
    finally:
        handle_tty("restore")
        sys.exit(rc)


if __name__ == '__main__':
    run()
