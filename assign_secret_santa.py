from os import name
import random
import json
import base64
import datetime

ENCODE_NAMES = True

class FamilyMember:
    def __init__(self, name: str):
        self.name = name
        self.magic_code = random.randint(100, 999)
        self.receiver = None

    def to_dict(self):
        return {
            'name': self.name,
            'magic_code': self.magic_code,
            'receiver': self.receiver
        }
    
class FamilyGroup:
    def __init__(self):
        self.members: list[FamilyMember] = []
        self.forbidden_pairs: list[list[str]] = []

    def _check_forbidden_pairs(self, person1, person2):
        is_forbidden = [decode_name(person1), decode_name(person2)] in self.forbidden_pairs or [decode_name(person2), decode_name(person1)] in self.forbidden_pairs
        if is_forbidden:
            print(f"🚫 {person1} and {person2} are forbidden to exchange gifts")
        return is_forbidden

    def add_member(self, member_name: str):
        self.members.append(FamilyMember(member_name))

    def assign_gifts(self, attempt=1):
        self_gifted = False
        forbidden_paired = False

        # Create a random receivers array
        receivers = [member.name for member in self.members]
        random.shuffle(receivers)

        # Assign the shuffled list to family members
        for i, member in enumerate(self.members):
            giver_name = member.name
            receiver_name = receivers[i]
            if giver_name == receiver_name:
                self_gifted = True
                print(f"🫠 Failed because {giver_name} cannot give a gift to themselves")
                break
            if self._check_forbidden_pairs(giver_name, receiver_name):
                forbidden_paired = True
                break
            member.receiver = receiver_name

        if self_gifted or forbidden_paired:
            print(f"[{attempt}] 🎲 Redo - {self_gifted=} {forbidden_paired=}")
            self.assign_gifts(attempt + 1)
        else:
            print(f"🎅 Successfully completed in {attempt} attempts.")

            
    def get_member(self, name:str):
        for member in self.members:
            if member.name == name:
                return member
        return None

    def get_members(self):
        members = []
        for member in self.members:
            members.append(member.to_dict())
        return members

def decode_name(encoded_name):
    return base64.b64decode(encoded_name.encode()).decode('utf-8') if ENCODE_NAMES else encoded_name

def encode_name(name):
    return base64.b64encode(name.encode()).decode('utf-8') if ENCODE_NAMES else name



def main():

    family = FamilyGroup()
    family_codes = []
    run_time = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")

    # pull json from group_config.json
    with open('family_config.json', 'r') as f:
        family_config = json.load(f)

    for member in family_config.get('family_members', []):
        input_name = member.get('name')
        name = encode_name(input_name)
        family.add_member(name)
        family_codes.append({
            'name': input_name,
            'magic_code': family.get_member(name).magic_code
        })

    family.forbidden_pairs = family_config.get('forbidden_pairs', [])

    family.assign_gifts()

    output = {
        "date": datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p"),
        "encoded": ENCODE_NAMES,
        "family": family.get_members()
    }
    
    for member in family.members:
        print(f"{member.name} should give a gift to {member.receiver}")

        # save the output to a JSON file
    with open('gift_assignments.json', 'w') as f:
        json.dump(output, f, indent=4)

    with open('family_codes.json', 'w') as f:
        json.dump({
            "date": run_time,
            "family": family_codes
        }, f, indent=4)

if __name__ == "__main__":

    main()
