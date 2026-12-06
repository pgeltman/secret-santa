from os import name
import random
import json
import base64



class FamilyMember:
    def __init__(self, name: str, gender: str):
        self.name = name
        self.gender = gender
        self.receiver = None

    def to_dict(self):
        return {
            'name': self.name,
            'gender': self.gender,
            'receiver': self.receiver
        }
    
class FamilyGroup:
    def __init__(self):
        self.members: list[FamilyMember] = []
        self.forbidden_pairs: list[tuple[str, str]] = []

    def _check_forbidden_pairs(self, person1, person2):
        is_forbidden = (person1, person2) in self.forbidden_pairs or (person2, person1) in self.forbidden_pairs
        if is_forbidden:
            print(f"🚫 {person1} and {person2} are forbidden to exchange gifts")
        return is_forbidden

    def add_member(self, member):
        self.members.append(member)

    def assign_gifts(self, attempt=1):
        self_gifted = False
        forbidden_paired = False

        # Create a random receivers array
        receivers = [member.name for member in self.members]
        random.shuffle(receivers)

        # Assign the shuffled list to family members
        for i, member in enumerate(self.members):
            giver = member.name
            receiver = receivers[i]
            if giver == receiver:
                self_gifted = True
                print(f"🫠 Failed because {giver} cannot give a gift to themselves")
                break
            if self._check_forbidden_pairs(giver, receiver):
                forbidden_paired = True
                break
            member.receiver = receiver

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

    def get_member_names(self):
        return [member.name for member in self.members]

def check_forbidden_pairs(forbidden_pairs, person1, person2):
    is_forbidden = (person1, person2) in forbidden_pairs or (person2, person1) in forbidden_pairs
    if is_forbidden:
        print(f"🚫 {person1} and {person2} are forbidden to exchange gifts")
    return is_forbidden

def encode_name(name):
    return base64.b64encode(name.encode()).decode('utf-8')



def main():

    family = FamilyGroup()

    # pull json from group_config.json
    with open('family_config.json', 'r') as f:
        family_config = json.load(f)

    for member in family_config.get('family_members', []):
        name = member.get('name') if SHOW_NAMES else encode_name(member.get('name'))
        gender = member.get('gender')
        family.add_member(FamilyMember(name, gender))

    family.forbidden_pairs = family_config.get('forbidden_pairs', [])
    family.assign_gifts()

    output = []
    for member in family.members:
        print(f"{member.name} should give a gift to {member.receiver}")
        output.append({"giver": member.name, "receiver": member.receiver})

        # save the output to a JSON file
    with open('gift_assignments.json', 'w') as f:
        json.dump(output, f, indent=4)



if __name__ == "__main__":
    SHOW_NAMES = False
    main()
