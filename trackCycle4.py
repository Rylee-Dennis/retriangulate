import csv
import ast
import pandas as pd
import regina
import re


def string_to_isomorphism3(iso_str):
    # Find all components: source simplex index -> target simplex index (vertex permutation code)
    # Example format matching: 0 -> 3 (2301)
    pattern = r"(\d+)\s*->\s*(\d+)\s*\((\d+)\)"
    matches = re.findall(pattern, iso_str)

  
    if not matches:
        raise ValueError("ERROR")
        
    # Count the number of simplices based on parsed data
    num_simplices = len(matches)

   
    # Initialize an empty 3D isomorphism object with the given number of simplices
    iso = Isomorphism3(num_simplices)
   
    # Populate the isomorphism mapping
    for src_simp, dest_simp, perm_str in matches:
        src_idx = int(src_simp)
        dest_idx = int(dest_simp)
        perm = tuple((int(n) for n in perm_str))
        
        # Set the destination simplex image
        iso.setSimpImage(src_idx, dest_idx)
        
        # Convert the 4-digit permutation string (e.g., '2301') into a Perm4 object
        perm_code = Perm4(perm)
        
        # Set the vertex mapping (facet permutation)
        iso.setFacetPerm(src_idx, perm_code)
        
    return iso


def trackRelabel(dict1, dict2, dict3, dict4):

    unchanged = set()

    ### want length -3 since first move is always a 2-3
    for r in range(len(dict1)-3):
        if dict1[r] == -1:
            # face is killed
            # print(r, "died")
            continue
        else:
            key1 = dict1[r]
            # print("r=",r, "key1=", key1)

            if dict2[key1] == -1:
                # face is killed
                # print(r, "died second")
                continue
            else:
                key2 = dict2[key1]
                # print("r=",r, "key2=", key2)
                if dict3[key2] == -1:
                    # face is killed
                    # print(r, "died third")
                    continue
                else:
                    key3 = dict3[key2]
                    # print("r=",r, "key3=", key3)
                    if dict4[key3] == -1:
                        # face is killed
                        # print(r, "died last")
                        continue
                    else:
                        key4 = dict4[key3]
                        # print("r=",r, "key4=", key4)
                        # face survives the cycle
                        unchanged.add(r)
        
    return unchanged


def removeUnchanged(tri, faces):
     for i in faces:
        f = tri.triangle(i)
        emb = f.embedding(0)
        tet = emb.simplex()
        t = emb.face()
        tet.unjoin( t)


def killComponent(tri, comps):
    killTets = []
    for i in range(comps):
        comp = tri.component(i)
        unglued = True
        for tet in comp.tetrahedra():
            for face in range(4):
                if tet.adjacentSimplex(face) is not None:
                    unglued = False
                    break
            if not unglued:
                break
        if unglued:
            for tet in comp.tetrahedra():
                killTets.append(tet)
    for tet in killTets:
        tri.removeTetrahedron(tet)


def killCaba(tri):
    killTets = []
    for c in range(comps):
    #     comp = tri.component(c)
        triComps = tri.triangulateComponents()
        for comp in triComps:
            # comp = tri.component(i)
            caba = Triangulation3.fromIsoSig('caba')
            if comp.isIsomorphicTo(caba):
                print("FOUND CABA")
                for tet in comp.tetrahedra():
                    killTets.append(tet) 
            else:
                print("something else")
    return killTets
    # for tet in killTets:
    #     tri.removeTetrahedron(tet)



"""
FILE FORMAT

rowList[n][0] = isoSig_0
rowList[n][1] = isoSig_1
rowList[n][2] = 'face / edge'
rowList[n][3] = face # / edge #
rowList[n][4] = 'tets'
rowList[n][5] = tet numbering
rowList[n][6] = 'edge relabeling'
rowList[n][7] = edge relabeling dictionary
rowList[n][8] = 'face relabeling'
rowList[n][9] = face relabeling dictionary
rowList[n][10] = regina.Isomorphism

"""

 
filename = '/Users/ryleedennis/Documents/Code/6/6cycleType_len4_pruneS3.csv' 

# Read the CSV file into a DataFrame
# skipping the empty rows
df = pd.read_csv(filename, header=None).dropna(how="all")

# Convert the DataFrame rows into a list of lists (strings/values)
rowList = df.values.tolist()

# Convert the edge and face relabelings back to dictionaries
# Convert the isomorphism back to an isomorphism object
for row in rowList:
    edgeString = row[7]
    faceString = row[9]
    edgeDict = ast.literal_eval(edgeString)
    faceDict = ast.literal_eval(faceString)
    row[7] = edgeDict
    row[9] = faceDict
    iso_obj = string_to_isomorphism3(row[10])
    row[10] = iso_obj
    tetNums = ast.literal_eval(row[5])
    row[5] = list(tetNums)
   


BIG_LIST = []
for j in range(len(rowList)):
    sig = []
    jj = (j)%4
    if jj == 0:
        ### STEP 1
        dict1 = rowList[j][9]
        dict2 = rowList[j+1][9]
        dict3 = rowList[j+2][9]
        dict4 = rowList[j+3][9]

        # find faces that are unchanged throughout the cycle
        surviveFaces = trackRelabel(dict1, dict2, dict3, dict4)

        ### STEP 1
        T = Triangulation3.fromIsoSig(rowList[j][0])


        iso = T.findAllIsomorphisms(T)
        print("first iso", iso)


        # sort the faces so unjoin in descending order
        # if not in descending order, ungluing smaller
        # face nums first changes later face nums
        faces = []
        for i in surviveFaces:
            faces.append(i)
        faces.sort(reverse=True)
        print(faces, j)
        # remove the things unchanged by the move
        removeUnchanged(T, faces)
        comps = T.countComponents()
        if comps > 1:
            killComponent(T, comps)
            comps_1 = T.countComponents()
            if comps_1 != 1:
                continue
                # killTets = killCaba(T)
                # for t in killTets:
                #     T.removeTetrahedron(t)

    
        # get isoSig for the bit(s) that are altered by the move
        newSig = T.isoSig()
        print(newSig)
        sig.append(newSig)


        ### STEP 2
        T_1R = Triangulation3.fromIsoSig(rowList[j+1][0])

        # Need to use inverse of isomorphism to get back the labeling 
        # created by applying the previous move
        iso = rowList[j][10].inverse()
        T_1 = iso(T_1R)

        # sort the (relabeled) faces to unjoin in descending order
        faces = []
        for i in surviveFaces:
                faces.append(dict1[i])
        faces.sort(reverse=True)

        # remove the things unchanged by the move
        removeUnchanged(T_1, faces)
        comps = T_1.countComponents()
        if comps > 1:
            killComponent(T_1, comps)
            comps_1 = T_1.countComponents()
            if comps_1 != 1:
                continue
                # killCaba(T_1)       

        # get isoSig for the bit(s) that are altered by the move
        newSig_1 = T_1.isoSig()
        print(newSig_1)
        sig.append(newSig_1)


        ### STEP 3
        T_2R = Triangulation3.fromIsoSig(rowList[j+2][0])

        # Need to use inverse of isomorphism to get back the labeling 
        # created by applying the previous move
        iso = rowList[j+1][10].inverse()
        T_2 = iso(T_2R)


        # sort the (relabeled) faces to unjoin in descending order
        faces = []
        for i in surviveFaces:
                faces.append(dict2[dict1[i]])
        faces.sort(reverse=True)

        # remove the things unchanged by the move
        removeUnchanged(T_2, faces)
        comps = T_2.countComponents()
        if comps > 1:
            killComponent(T_2, comps)
            comps_1 = T_2.countComponents()
            if comps_1 != 1:
                continue
                # killCaba(T_2)       

        # get isoSig for the bit(s) that are altered by the move
        newSig_2 = T_2.isoSig()
        print(newSig_2)
        sig.append(newSig_2)


        ### STEP 4
        T_3R = Triangulation3.fromIsoSig(rowList[j+3][0])

        # Need to use inverse of isomorphism to get back the labeling 
        # created by applying the previous move
        iso = rowList[j+2][10].inverse()
        T_3 = iso(T_3R)

        # sort the (relabeled) faces to unjoin in descending order
        faces = []
        for i in surviveFaces:
                faces.append(dict3[dict2[dict1[i]]])
        faces.sort(reverse=True)
        # print(faces)
        # remove the things unchanged by the move
        removeUnchanged(T_3, faces)
        comps = T_3.countComponents()
        if comps > 1:
            killComponent(T_3, comps)
            comps_1 = T_3.countComponents()
            if comps_1 != 1:
                continue
                # killCaba(T_3)     

        # get isoSig for the bit(s) that are altered by the move
        newSig_3 = T_3.isoSig()
        print(newSig_3)
        sig.append(newSig_3)
        sig.append(j)

        BIG_LIST.append(sig)

# print(BIG_LIST)
# print(len(BIG_LIST))

# with open('6cycleSig_len4_pruneS3.csv', 'w', newline='') as h:  
#    writer = csv.writer(h)
#    for item in BIG_LIST:
#        writer.writerow([item])    


