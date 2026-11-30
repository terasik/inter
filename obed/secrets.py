"""
handle vault commands

vault -r, --read [file]     -> read vault-ids/passwords from stdin or password
vault -p, --print           -> show password
vault -s, --set             -> set/change existing passwords
vault -h, --help            -> show help
vault-id [id, [id]]         -> set vault ids 
                                if no posit. args show vault ids only 
vault-id -m OLD NEW         -> change name of vault id
"""
import re
from getpass import getpass
import cmd2


vault_id_rgx=r'[a-zA-Z_0-9]+'
vault_id_choices=(";break", ";stop")

class VaultData:
    """ class for vault password data
    (vault_ids, passwords)
    """
    vault_data={}

class ObedVault():
    """ vault password """
  
    def vault_data_print(self, args):
        """ print vault ids
        if no vault_ids provided print 
        everything
        """
        ret=[]
        if args.vault_ids:
            for vid in args.vault_ids:
                if vid in self.vault_data:
                    self.poutput("vault_id=%s, password=%s" % (vid, self.vault_data[vid]))
                    ret.append(True)
                else:
                    ret.append(False)
        else:
            for vid,pwd in self.vault_data.items():
                self.poutput("vault_id=%s, password=%s" % (vid,pwd))
            ret.append(True)
        return any(ret)
        

    def ask_vault_id_passwd(self, vid, try_cnt=3):
        """ function that read vault_id(vid) from stdin
        """
        for _ in range(try_cnt):
            p=getpass("password for vault_id=%s: " % vid)
            p=p.strip()
            if not p:
                self.pwarning("invalid or empty password")
                continue
            return p
        self.perror("invalid or empty password provided")
        return
      
    def check_and_set_vault_data(self, vid):
        """ check if vault_id (vid) already exists
        and set/change password of this id
        """
        # if vvault id already exists in vault_data
        if vid in self.vault_choice_provider():
            # if vault_id already exists and has passwd
            self.poutput("vault_id=%s alread exists with password=%s" % (vid, self.vault_data[vid]))
            i=self.read_input("change password for vault_id=%s ? " % vid,
                    completion_mode=cmd2.CompletionMode.CUSTOM,
                    choices=["yes", "no"])
            if re.match("yes|ja|y|j", i, re.I):
                p=self.ask_vault_id_passwd(vid)
                if p:
                    self.vault_data[vid]=p
                    return True
            return 
        # if vault id not in vault data
        else:
            self.poutput("vault_id=%s doen't exits. provide password" % vid)
            p=self.ask_vault_id_passwd(vid)
            if p:
                self.vault_data.update({vid: p})
                return True
            return

    def vault_data_delete(self, args):
        """ delete vault_id's
        """
        ret=[]
        for vid in args.vault_ids:
            if vid in self.vault_data:
                print(f"delete vid {vid}")
                del self.vault_data[vid]
                ret.append(True)
            else:
                self.perror(f"vault_id '{vid}' doesn't exist")
        return any(ret)


    def vault_data_read(self, args):
        """ read passwords from stdin
        if no vault_ids provided ask also for vault_id names
        """
        ret=[]
        # if vault_ids was provided
        if args.vault_ids:
            for vid in args.vault_ids:
                ret.append(self.check_and_set_vault_data(vid))
        # no vault_id provided
        else:
            self.poutput("no vault_ids was provided. asking for vault_ids and their passwords\n"
                    "break asking loop with ';break', ';stop' or Ctrl-C")
            try:      
                while True:
                    vid=self.read_input("new vault id: ",
                            completion_mode=cmd2.CompletionMode.CUSTOM,
                            choices=vault_id_choices)
                    if vid in vault_id_choices:
                        self.pwarning(f"'{vid}' already exists")
                    elif re.match(vault_id_rgx, vid):
                        self.check_and_set_vault_data(vid)
                        ret.append(True)
                    else:
                        self.perror(f"vault id {vid} doesn't match regex {vault_id_rgx}. provide new vault id")
            except KeyboardInterrupt:
                self.poutput("stop the mystery vault id asking train")
        return any(ret)
          


    def vault_data_load_file(self, args):
        """ loading vault id file with format
        # comment
        vault_id = password
        ...
        vault_id_N = password_N
        """
        try:
            with open(args.load_file[0]) as f:
                lines=f.readlines()
            for cnt,line in enumerate(lines):
                line=line.strip()
                # empty line
                if not line:
                    continue
                #  comments
                if re.search(r'^\s*[#;]', line):
                    continue
                r=re.match(rf'^\s*(?P<vault_id>{vault_id_rgx})\s*=\s*(?P<passwd>[^\s"\']+)\s*$', line)
                if r:
                    vid=r.group("vault_id")
                    passwd=r.group("passwd")
                    #self.poutput(" line %s -> ok vid=%s password=%s" % (cnt, vid, passwd))
                    if vid in self.vault_data and self.vault_data[vid]!=passwd:
                        self.pwarning("overwriting vault id %s" % vid) 
                    self.vault_data.update({vid: passwd})
                else:
                    self.pwarning("ignoring line %s (%s)" %(cnt,line))
            return True
        except Exception as exc:
            self.perror(f"error ({type(exc).__name__}) while loading vault file:: {exc}")
            return


    def handle_vault_args(self, args):
        """ get vault ids from args (argpraser)
        if -r option is provided read password from stdin
        if -l option provided load file
        if no of both options, set only vault_ids
        """
        ret=[]
        for action in ["read", "load_file", "delete", "print"]:
            if getattr(args, action, None):
                return getattr(self, f"vault_data_{action}")(args)
        else:
            for vid in args.vault_ids:
                ret.append(self.check_and_set_vault_data(vid, False))
            return any(ret)
                
        

    

  

  

