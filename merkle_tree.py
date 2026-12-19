from hash_function import sha256_

def merkle_root_(records):
    if not records:
        raise ValueError("no transactions")

    hashes = [sha256_(record) for record in records]
    while len(hashes)>1:
        if len(hashes)%2!=0:
            hashes.append(hashes[-1])

        new_hashes = []
        for i in range(0, len(hashes), 2):
            combined=hashes[i]+hashes[i+1]
            new_hashes.append(sha256_(combined))

        hashes=new_hashes
    return hashes[0]