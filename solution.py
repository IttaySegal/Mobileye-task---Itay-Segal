from email import message_from_string
from sys import version_info
from typing import List
import json

class Solution:
    def __init__(self, data_file_path: str, protocol_json_path: str):
        self.data_file_path = data_file_path
        self.protocol_json_path = protocol_json_path

    '''there are some more helper functions that i could have done, but sadly i did not have the time to implement them and to check if they worked correctly.
    for example i could implemented protocol retrieval from the data file, and i could have implemented a function to check if the protocol is in the protocols json file.
    also, i could have implemented a function to check if the protocol is in the data file.
    another implementation i could have done was to split each lines in the data file, and create a dictionary of each line, where the key is the protocol and the value is the message.
    '''

    def open_data_file(self, file_path: str) -> List[str]:
        """
        Helper function to open a file and return its lines.
        Raises FileNotFoundError if the file does not exist.
        """
        try:
            with open(file_path, 'r') as file:
                lines = file.readlines()
            if not lines:
                raise ValueError(f"File '{file_path}' is empty.")
            return lines
        except FileNotFoundError:
            raise FileNotFoundError(f"File '{file_path}' not found.")
        except Exception as e:
            raise Exception(f"An error occurred while reading the file '{file_path}': {e}")

    def open_protocol_json(self) -> dict:
        """
        Helper function to open the protocol JSON file and return its content.
        Raises FileNotFoundError if the file does not exist.
        """
        try:
            with open(self.protocol_json_path, 'r') as file:
                protocols_data = json.load(file)
            return protocols_data
        except FileNotFoundError:
            raise FileNotFoundError(f"Protocol JSON file '{self.protocol_json_path}' not found.")
        except json.JSONDecodeError:
            raise ValueError(f"Protocol JSON file '{self.protocol_json_path}' is not a valid JSON file.")
        except Exception as e:
            raise Exception(f"An error occurred while reading the protocol JSON file: {e}")

    def hexadecimal_decode(self, hex_string: str) -> str:
        try:
            regular_string = bytes.fromhex(hex_string).decode('ascii')
        except ValueError:
            raise ValueError("Data part of the first line is not valid hexadecimal bytes.")
        return regular_string
    # Question 1: What is the version name used in the communication session?

    def q1(self) -> str:
        # version name is the first line in the data file
        # we need to check if the file exists and is not empty
        lines = self.open_data_file(file_path=self.data_file_path)
        # read the first line of the data file
        first_line = lines[0]


        if 'bytes,' not in first_line:
            raise ValueError("First line of the data file does not contain 'bytes,'.")
        # split the first line to get the part after 'bytes,'
        data_part = first_line.split('bytes,')[1].strip()
        version_name = self.hexadecimal_decode(data_part)

        return version_name



    # Question 2: Which protocols have wrong messages frequency in the session compared to their expected frequency based on FPS?
    def q2(self) -> List[str]:
        # FPS 36 -> expected messages frequency is 164
        # FPS 18 -> expected messages frequency is 84
        # FPS 9 -> expected messages frequency is 48
        # FPS 1 -> expected messages frequency is 1
        expected_frequencies = {
            36: 164,
            18: 84,
            9: 48,
            1: 1
        }
        #open data session file
        lines = self.open_data_file(file_path=self.data_file_path)
        # open protocols
        protocols_data = self.open_protocol_json()
        protocols_by_version = protocols_data.get('protocols_by_version', {})

        protocols_with_wrong_frequency = []
        for version, version_data in protocols_by_version.items():
            id_type = version_data.get('id_type')
            protocols = version_data.get('protocols', [])
            if not protocols:
                continue
            for protocol in protocols:
                # convert the protocol to integer based on the id_type
                if id_type == 'dec':
                    protocol_id = int(protocol)
                elif id_type == 'hex':
                    protocol_id = int(protocol, 16)
                else:
                    raise ValueError(f"Unknown id_type '{id_type}' in version '{version}'.")

                # get the expected frequency from the protocols data
                protocol_info = protocols_data.get('protocols', {}).get(hex(protocol_id), {})
                fps = protocol_info.get('fps')
                if fps is None or fps not in expected_frequencies:
                    continue
                expected_frequency = expected_frequencies[fps]

                # count the messages for this protocol in the session
                message_count = sum(1 for line in lines if f'protocol={protocol_id}' in line)

                # check if the message count is different from the expected frequency
                if message_count != expected_frequency:
                    protocols_with_wrong_frequency.append(protocol)
        return list(set(protocols_with_wrong_frequency))




    # Question 3: Which protocols are listed as relevant for the version but are missing in the data file?
    def q3(self) -> List[str]:
        # open data
        lines = self.open_data_file(self.data_file_path)
        # open protocols

        protocols_in_data = set()
        for line in lines:
            if 'W,' in line:
                parts = line.split('W,')
                if len(parts) > 0:
                    protocol_part = parts[1].split(',')[0].strip()
                    if protocol_part.startswith('0x'):
                        protocols_in_data.add(protocol_part)
        # open protocols json
        protocols_data = self.open_protocol_json()
        protocols_by_version = protocols_data.get('protocols_by_version', {})
        if not protocols_by_version:
            raise ValueError("No protocols found in the protocol JSON file.")
        protocols_missing_in_data = []
        for version, version_data in protocols_by_version.items():
            id_type = version_data.get('id_type')
            protocols = version_data.get('protocols', [])
            if not protocols:
                continue
            for protocol in protocols:
                # convert the protocol to hexadecimal based on the id_type
                if id_type == 'dec':
                    protocol_id = hex(int(protocol))
                elif id_type == 'hex':
                    protocol_id = protocol
                else:
                    raise ValueError(f"Unknown id_type '{id_type}' in version '{version}'.")

                # check if the protocol is in the data file
                if protocol_id not in protocols_in_data:
                    protocols_missing_in_data.append(protocol_id)
        return list(set(protocols_missing_in_data))




    # Question 4: Which protocols appear in the data file but are not listed as relevant for the version?
    def q4(self) -> List[str]:
        # open data and protocols
        lines = self.open_data_file(self.data_file_path)
        protocols_data = self.open_protocol_json()
        protocols_by_version = protocols_data.get('protocols_by_version', {})
        # get the version name from the first line of the data file
        data_part = lines[0].split('bytes,')[1].strip()
        version_name = self.hexadecimal_decode(data_part)
        # print(version_name) # for debugging
        if version_name not in protocols_by_version:
            raise ValueError(f"Version '{version_name}' not found in the protocol JSON file.")
        # get the protocols for the version
        version_data = protocols_by_version[version_name]
        id_type = version_data.get('id_type')
        protocols = version_data.get('protocols', [])
        if not protocols:
            raise ValueError(f"No protocols found for version '{version_name}' in the protocol JSON file.")
        protocols_in_data = set()
        for line in lines:
            if 'W,' in line:
                parts = line.split('W,')
                if len(parts) > 0:
                    protocol_part = parts[1].split(',')[0].strip()
                    if protocol_part.startswith('0x'):
                        protocols_in_data.add(protocol_part)
        # convert protocols to hexadecimal based on the id_type
        # check if protocol_id is in protocols_in_data
        protocols_in_json = set()
        for protocol in protocols:
            if id_type == 'dec':
                protocol_id = hex(int(protocol))
                # print(f"Converting protocol {protocol} to hex: {protocol_id}")  # for debugging
            elif id_type == 'hex':
                protocol_id = protocol
            else:
                raise ValueError(f"Unknown id_type '{id_type}' in version '{version_name}'.")
            protocols_in_json.add(protocol_id)
        # find protocols that are in data but not in json
        protocols_not_in_json = []
        for protocol in protocols_in_data:
            if protocol not in protocols_in_json:
                protocols_not_in_json.append(protocol)
        return list(set(protocols_not_in_json))


    # Question 5: Which protocols have at least one message in the session with mismatch between the expected size integer and the actual message content size?
    def q5(self) -> List[str]:
        # open data file
        lines = self.open_data_file(self.data_file_path)
        message_with_size_mismatch = []
        for line in lines[1:]:
            if 'bytes,' not in line:
                continue
            parts = line.split('bytes,')
            if len(parts) < 2:
                continue
            # partsp[1] is the message part
            message_part = parts[1].strip().replace(' ', '')
            # get the message size from the message part
            message_size = len(message_part) // 2  # each byte is represented by two

            # extract the size of the message from the first part
            size_part = parts[0].strip().split(',')[-1].strip()
            # get it into an integer
            try:
                expected_size = int(size_part)
            except ValueError:
                raise ValueError(f"Expected size '{size_part}' is not a valid integer.")

            if message_size != expected_size:
                # if the message size is not equal to the expected size, add the protocol to the list
                # we need to extract the protocol part from parts which is the 0x part
                protocol_part = parts[0].strip().split(',')[2].strip()
                # print(f"Protocol part: {protocol_part}")  # for debugging

                if protocol_part.startswith('0x'):
                    message_with_size_mismatch.append(protocol_part)
                else:
                    continue
                    # print(f"Protocol part '{protocol_part}' does not start with '0x'. Skipping this line.")  # for debugging
        # remove duplicates
        message_with_size_mismatch = list(set(message_with_size_mismatch))
        return message_with_size_mismatch




    # Question 6: Which protocols are marked as non dynamic_size in protocol.json, but appear with inconsistent expected message sizes Integer in the data file?
    def q6(self) -> List[str]:
        # open data file
        lines = self.open_data_file(self.data_file_path)
        # open protocols json
        protocols_data = self.open_protocol_json()
        # to solve this question, we need to first create a set of protocols that are marked as non dynamic_size
        non_dynamic_size_protocols = set()
        protocols = protocols_data.get('protocols', {})
        if not protocols:
            raise ValueError("No protocols found in the protocol JSON file.")
        for protocol_id, protocol_info in protocols.items():
            if not protocol_info.get('dynamic_size', True):
                non_dynamic_size_protocols.add(protocol_id)
        # now that we have the set of non dynamic_size protocols, we can check the data file
        # we need to create a dictionary of each protocol from the non dynmaic in the data file, where the key is the protocol, and the value is a set of expected sizes
        # if the set of expected sizes has more than one element, then we have a mismatch
        protocol_expected_sizes = {}
        for line in lines[1:]:
            # retrieve the protocol part and the expected size from the line
            if 'bytes,' not in line:
                continue
            parts = line.split('bytes,')
            if len(parts) < 2:
                continue
            # partsp[1] is the message part
            # retrieve the protocol part
            protocol_part = parts[0].strip().split(',')[2].strip()
            if protocol_part.startswith('0x'):
                protocol_id = protocol_part
            else:
                continue
                # print(f"Protocol part '{protocol_part}' does not start with '0x'. Skipping this line.")  # for debugging
            # retrieve the expected size from the first part
            size_part = parts[0].strip().split(',')[-1].strip()
            # get it into an integer
            try:
                expected_size = int(size_part)
            except ValueError:
                raise ValueError(f"Expected size '{size_part}' is not a valid integer.")
            # check if the protocol is in the non dynamic size protocols
            if protocol_id in non_dynamic_size_protocols:
                if protocol_id not in protocol_expected_sizes:
                    protocol_expected_sizes[protocol_id] = set()
                protocol_expected_sizes[protocol_id].add(expected_size)
        # now we need to check if any protocol has more than one expected size
        protocols_with_size_mismatch = []
        for protocol_id, expected_sizes in protocol_expected_sizes.items():
            if len(expected_sizes) > 1:
                protocols_with_size_mismatch.append(protocol_id)
        return protocols_with_size_mismatch


if __name__ == '__main__':
    print(f'q1: {Solution('data.txt', 'protocol.json').q1()}')
    print(f'q2: {Solution("data.txt", "protocol.json").q2()}')
    print(f'q3: {Solution("data.txt", "protocol.json").q3()}')
    print(f'q4: {Solution("data.txt", "protocol.json").q4()}')
    print(f'q5: {Solution("data.txt", "protocol.json").q5()}')
    print(f'q6: {Solution("data.txt", "protocol.json").q6()}')