from hash_function import sha256

def merkle_root(records):
    if not records:
        raise ValueError("no transactions")

    hashes = [sha256(record) for record in records]
    while len(hashes)>1:
        if len(hashes)%2!=0:
            hashes.append(hashes[-1])

        new_hashes = []
        for i in range(0, len(hashes), 2):
            combined=hashes[i]+hashes[i+1]
            new_hashes.append(sha256(combined))

        hashes=new_hashes
    return hashes[0]